"""Reconcile PostgreSQL OLTP + 24 Excel workbooks against dw_crossfit by month and branch."""

from __future__ import annotations

from collections import defaultdict
from decimal import Decimal
from pathlib import Path
import re
import subprocess
import sys

from openpyxl import load_workbook


REPO_ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = REPO_ROOT / ".env"
DW_SQL_PATH = REPO_ROOT / "qa" / "sql" / "10_dw_totals.sql"
SRC_SQL_PATH = REPO_ROOT / "qa" / "sql" / "11_source_totals.sql"
EXCEL_DIR = REPO_ROOT / "data" / "excel"


def read_postgres_user() -> str:
    """Read POSTGRES_USER from .env, defaulting to crossfit."""
    if ENV_PATH.exists():
        for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
            if line.startswith("POSTGRES_USER="):
                return line.split("=", 1)[1].strip()
    return "crossfit"


def run_psql_csv(user: str, database: str, sql_text: str) -> list[list[str]]:
    """Run SQL against Docker postgres and return unaligned pipe-delimited rows."""
    cmd = [
        "docker",
        "compose",
        "exec",
        "-T",
        "postgres",
        "psql",
        "-U",
        user,
        "-d",
        database,
        "-At",
        "-F",
        "|",
        "-v",
        "ON_ERROR_STOP=1",
    ]
    res = subprocess.run(cmd, cwd=REPO_ROOT, input=sql_text.encode("utf-8"), capture_output=True)
    if res.returncode != 0:
        raise RuntimeError(res.stderr.decode("utf-8", errors="replace").strip())
    rows: list[list[str]] = []
    for line in res.stdout.decode("utf-8").splitlines():
        if line.strip():
            rows.append(line.split("|"))
    return rows


def normalize_spaces(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip())


def load_branch_canonical_map(user: str) -> dict[str, str]:
    """Map lowercase branch name -> canonical nombre_sede from dw.dim_sede."""
    rows = run_psql_csv(user, "dw_crossfit", "SELECT LOWER(nombre_sede), nombre_sede FROM dw.dim_sede;")
    return {r[0]: r[1] for r in rows}


def read_excel_totals(
    branch_map: dict[str, str],
) -> tuple[dict[tuple[str, str, str], tuple[int, Decimal]], dict[tuple[str, str, str], tuple[int, Decimal]]]:
    """Read all 24 monthly Excel workbooks and split clean rows vs duplicate id_transaccion rows."""
    clean: dict[tuple[str, str, str], list] = defaultdict(lambda: [0, Decimal("0.00")])
    dups: dict[tuple[str, str, str], list] = defaultdict(lambda: [0, Decimal("0.00")])
    seen_tx: set[tuple[str, str]] = set()

    files = sorted(EXCEL_DIR.glob("ventas_*.xlsx"))
    if len(files) != 24:
        raise RuntimeError(f"Expected 24 Excel files in {EXCEL_DIR}, found {len(files)}")

    for path in files:
        wb = load_workbook(path, read_only=True, data_only=True)
        for sheet in ("Cafeteria", "Tienda", "Agendas"):
            ws = wb[sheet]
            for row in ws.iter_rows(min_row=2, values_only=True):
                tx_id = str(row[0]).strip()
                fecha_txt = str(row[1]).strip()
                branch_raw = normalize_spaces(str(row[2]))
                total_usd = Decimal(str(row[8]).replace(",", ".")).quantize(Decimal("0.01"))

                dd, mm, yyyy = fecha_txt.split("/")
                year_month = f"{yyyy}-{mm}"
                branch = branch_map.get(branch_raw.lower(), branch_raw)
                key = ("fact_ingresos_excel", year_month, branch)

                tx_key = (sheet, tx_id)
                if tx_key in seen_tx:
                    dups[key][0] += 1
                    dups[key][1] += total_usd
                else:
                    seen_tx.add(tx_key)
                    clean[key][0] += 1
                    clean[key][1] += total_usd
        wb.close()

    return (
        {k: (v[0], v[1]) for k, v in clean.items()},
        {k: (v[0], v[1]) for k, v in dups.items()},
    )


def main() -> int:
    user = read_postgres_user()
    branch_map = load_branch_canonical_map(user)

    dw_rows = run_psql_csv(user, "dw_crossfit", DW_SQL_PATH.read_text(encoding="utf-8"))
    src_rows = run_psql_csv(user, "crossfit_transaccional", SRC_SQL_PATH.read_text(encoding="utf-8"))
    rej_rows = run_psql_csv(
        user,
        "dw_crossfit",
        "SELECT nombre_proceso, tabla_origen, motivo, COUNT(*) FROM stg.rechazo_etl GROUP BY 1,2,3 ORDER BY 1,2;",
    )
    orphan_rows = run_psql_csv(
        user,
        "dw_crossfit",
        """
        SELECT 'fact_asistencia', COUNT(*) FROM dw.fact_asistencia f
        LEFT JOIN dw.dim_tiempo t ON t.sk_tiempo=f.sk_tiempo
        LEFT JOIN dw.dim_sede s ON s.sk_sede=f.sk_sede
        LEFT JOIN dw.dim_afiliado a ON a.sk_afiliado=f.sk_afiliado
        LEFT JOIN dw.dim_plan p ON p.sk_plan=f.sk_plan
        WHERE t.sk_tiempo IS NULL OR s.sk_sede IS NULL OR a.sk_afiliado IS NULL OR p.sk_plan IS NULL
        UNION ALL
        SELECT 'fact_ingresos', COUNT(*) FROM dw.fact_ingresos f
        LEFT JOIN dw.dim_tiempo t ON t.sk_tiempo=f.sk_tiempo
        LEFT JOIN dw.dim_sede s ON s.sk_sede=f.sk_sede
        LEFT JOIN dw.dim_afiliado a ON a.sk_afiliado=f.sk_afiliado
        LEFT JOIN dw.dim_plan p ON p.sk_plan=f.sk_plan
        LEFT JOIN dw.dim_servicio sv ON sv.sk_servicio=f.sk_servicio
        WHERE t.sk_tiempo IS NULL OR s.sk_sede IS NULL OR a.sk_afiliado IS NULL OR p.sk_plan IS NULL OR sv.sk_servicio IS NULL;
        """,
    )

    dw_map: dict[tuple[str, str, str], tuple[int, Decimal]] = {
        (r[0], r[1], r[2]): (int(r[3]), Decimal(r[4])) for r in dw_rows
    }

    src_map: dict[tuple[str, str, str], tuple[int, Decimal]] = {}
    out_of_scope_pre2024 = 0
    for r in src_rows:
        if r[0] == "fact_inscripciones_pre2024":
            out_of_scope_pre2024 += int(r[3])
            continue
        src_map[(r[0], r[1], r[2])] = (int(r[3]), Decimal(r[4]))

    excel_clean, excel_dups = read_excel_totals(branch_map)
    for k, v in excel_clean.items():
        src_map[k] = v

    all_keys = sorted(set(src_map.keys()) | set(dw_map.keys()))
    mismatches: list[tuple[tuple[str, str, str], int, Decimal, int, Decimal]] = []

    summary: dict[str, list] = defaultdict(lambda: [0, Decimal("0.00"), 0, Decimal("0.00")])
    for key in all_keys:
        sc, sa = src_map.get(key, (0, Decimal("0.00")))
        dc, da = dw_map.get(key, (0, Decimal("0.00")))
        fact = key[0]
        summary[fact][0] += sc
        summary[fact][1] += sa
        summary[fact][2] += dc
        summary[fact][3] += da
        if sc != dc or sa != da:
            mismatches.append((key, sc, sa, dc, da))

    total_excel_dups = sum(v[0] for v in excel_dups.values())
    total_excel_dup_amt = sum((v[1] for v in excel_dups.values()), Decimal("0.00"))
    total_rej_db = sum(int(r[3]) for r in rej_rows)

    print("=== CUADRE FUENTE (LIMPIA) vs DW POR HECHO (agregado de mes x sede) ===")
    print(f"{'Hecho':<22} {'Fuente':>10} {'DW':>10} {'Diff':>8} {'Monto Fuente':>15} {'Monto DW':>15} {'Diff $':>10}")
    print("-" * 96)
    for fact in sorted(summary.keys()):
        sc, sa, dc, da = summary[fact]
        print(f"{fact:<22} {sc:>10d} {dc:>10d} {sc - dc:>8d} {sa:>15,.2f} {da:>15,.2f} {sa - da:>10,.2f}")

    print("\n=== RESTAS DOCUMENTADAS (Fuente bruta - Rechazos - Fuera de alcance = DW) ===")
    print(f"- Duplicados Excel detectados en archivos : {total_excel_dups} filas ({total_excel_dup_amt:,.2f} USD)")
    print(f"- Registros en stg.rechazo_etl            : {total_rej_db} filas")
    for r in rej_rows:
        print(f"    * {r[0]} | {r[1]} | {r[2]}: {r[3]}")
    print(f"- Inscripciones 2023 (fuera de dim_tiempo): {out_of_scope_pre2024} filas")

    orphan_total = sum(int(r[1]) for r in orphan_rows)
    print(f"\n=== INTEGRIDAD REFERENCIAL (claves sin dimension): {orphan_total} ===")
    print(f"=== CELDAS (hecho x mes x sede) COMPARADAS: {len(all_keys)} | DIFERENCIAS: {len(mismatches)} ===")

    if mismatches or total_excel_dups != total_rej_db or orphan_total != 0:
        for key, sc, sa, dc, da in mismatches[:20]:
            print(f"  MISMATCH {key}: src=({sc}, {sa}) dw=({dc}, {da})")
        return 1

    print("\nRESULTADO: CUADRE EXITOSO (0 diferencias en conteos y montos por mes y sede).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
