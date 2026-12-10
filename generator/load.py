"""Load generated OLTP CSVs into PostgreSQL (crossfit_transaccional) via docker compose."""

from __future__ import annotations

import csv
from pathlib import Path
import subprocess
import sys


# Tables in foreign-key dependency order with their serial primary key column
TABLES_FK_ORDER = [
    ("pais", "id_pais"),
    ("sede", "id_sede"),
    ("plan", "id_plan"),
    ("servicio", "id_servicio"),
    ("afiliado", "id_afiliado"),
    ("inscripcion", "id_inscripcion"),
    ("pago_membresia", "id_pago"),
    ("cancelacion", "id_cancelacion"),
    ("acceso", "id_acceso"),
    ("encuesta", "id_encuesta"),
]


def read_postgres_user(env_path: Path) -> str:
    if not env_path.exists():
        return "crossfit"
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        if key.strip() == "POSTGRES_USER":
            cleaned = val.strip().strip('"').strip("'")
            if cleaned:
                return cleaned
    return "crossfit"


def run_psql(
    repo_root: Path,
    user: str,
    input_bytes: bytes,
    extra_args: list[str] | None = None,
) -> None:
    cmd = [
        "docker",
        "compose",
        "exec",
        "-T",
        "postgres",
        "psql",
        "-v",
        "ON_ERROR_STOP=1",
        "-U",
        user,
        "-d",
        "crossfit_transaccional",
    ]
    if extra_args:
        cmd.extend(extra_args)

    res = subprocess.run(cmd, cwd=repo_root, input=input_bytes, check=False)
    if res.returncode != 0:
        sys.exit(res.returncode)


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    user = read_postgres_user(repo_root / ".env")
    ddl_path = repo_root / "db" / "oltp" / "01_create_tables.sql"
    oltp_dir = repo_root / "data" / "oltp"

    if not ddl_path.exists():
        print(f"Missing DDL file: {ddl_path}", file=sys.stderr)
        sys.exit(1)

    # 1. Recreate OLTP tables
    print("Creating OLTP tables...")
    run_psql(repo_root, user, ddl_path.read_bytes())

    # 2. Load each CSV in FK order
    for table, _pk in TABLES_FK_ORDER:
        csv_path = oltp_dir / f"{table}.csv"
        if not csv_path.exists():
            print(f"Missing CSV file: {csv_path}", file=sys.stderr)
            sys.exit(1)

        with csv_path.open("r", encoding="utf-8", newline="") as f:
            header = next(csv.reader(f))
        cols_sql = ", ".join(header)
        copy_sql = f"COPY {table} ({cols_sql}) FROM STDIN WITH (FORMAT csv, HEADER true)"

        print(f"Loading {table}...")
        run_psql(repo_root, user, csv_path.read_bytes(), extra_args=["-c", copy_sql])

    # 3. Reset serial/bigserial sequences
    setval_lines = [
        f"SELECT setval(pg_get_serial_sequence('{table}', '{pk}'), COALESCE((SELECT MAX({pk}) FROM {table}), 1), true);"
        for table, pk in TABLES_FK_ORDER
    ]
    print("Resetting sequences...")
    run_psql(repo_root, user, ("\n".join(setval_lines) + "\n").encode("utf-8"))
    print("OLTP load completed successfully.")


if __name__ == "__main__":
    main()
