"""Validation checks for generated synthetic data in data/oltp/ and data/excel/.

Reads only from data/, normalizes dirty text and deduplicates Excel rows before
computing metrics, prints one line per check, and exits with code 1 if any fails.
"""

from __future__ import annotations

from collections import Counter, defaultdict
import csv
from datetime import date, datetime
from pathlib import Path
import re
import sys

from openpyxl import load_workbook


EXPECTED_HEADERS = {
    "pais": ["id_pais", "nombre", "continente"],
    "sede": ["id_sede", "id_pais", "nombre", "ciudad"],
    "plan": ["id_plan", "nombre", "precio_usd", "incluye_piscina", "horario_restringido"],
    "servicio": ["id_servicio", "nombre"],
    "afiliado": ["id_afiliado", "nombre", "sexo", "fecha_nacimiento"],
    "inscripcion": ["id_inscripcion", "id_afiliado", "id_plan", "id_sede", "fecha_inscripcion"],
    "pago_membresia": ["id_pago", "id_inscripcion", "fecha_pago", "concepto", "monto_usd"],
    "cancelacion": ["id_cancelacion", "id_inscripcion", "fecha_cancelacion", "motivo"],
    "acceso": ["id_acceso", "id_afiliado", "id_sede", "fecha_acceso", "hora_acceso"],
    "encuesta": ["id_encuesta", "id_afiliado", "id_sede", "id_servicio", "fecha_encuesta", "puntaje"],
}

EXCEL_SHEETS = ("Cafeteria", "Tienda", "Agendas")
EXCEL_COLUMNS = [
    "id_transaccion", "fecha", "sede", "id_afiliado",
    "servicio", "detalle", "cantidad", "precio_unitario", "total_usd",
]

DATE_RE = re.compile(r"^\d{2}/\d{2}/\d{4}$")
TIME_RE = re.compile(r"^\d{2}:\d{2}:\d{2}$")

VALID_REASONS_EXACT = {
    "Precio",
    "Competencia low cost",
    "Mudanza",
    "Salud",
    "Falta de tiempo",
    "Mala atención",
}
VALID_REASONS = {r.lower() for r in VALID_REASONS_EXACT}


class Checker:
    def __init__(self) -> None:
        self.failures = 0

    def check(self, name: str, condition: bool, detail: str = "") -> None:
        status = "PASS" if condition else "FAIL"
        suffix = f" ({detail})" if detail else ""
        print(f"{status}: {name}{suffix}")
        if not condition:
            self.failures += 1


def parse_ddmmyyyy(text: str) -> date | None:
    if not DATE_RE.match(text):
        return None
    try:
        return datetime.strptime(text, "%d/%m/%Y").date()
    except ValueError:
        return None


def read_csv_rows(path: Path, expected_cols: list[str]) -> tuple[bool, list[dict[str, str]]]:
    if not path.exists():
        return False, []
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        try:
            header = next(reader)
        except StopIteration:
            return False, []
        if header != expected_cols:
            return False, []
        rows = [dict(zip(header, r)) for r in reader]
        return True, rows


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    oltp_dir = repo_root / "data" / "oltp"
    excel_dir = repo_root / "data" / "excel"
    chk = Checker()

    # 1. Load and validate CSV schemas
    tables: dict[str, list[dict[str, str]]] = {}
    schemas_ok = True
    for tbl, cols in EXPECTED_HEADERS.items():
        ok, rows = read_csv_rows(oltp_dir / f"{tbl}.csv", cols)
        if not ok:
            schemas_ok = False
        tables[tbl] = rows
    chk.check("OLTP CSV files exist with exact Appendix B headers", schemas_ok)
    if not schemas_ok:
        sys.exit(1)

    countries = {int(r["id_pais"]): r for r in tables["pais"]}
    branches = {int(r["id_sede"]): r for r in tables["sede"]}
    plans = {int(r["id_plan"]): r for r in tables["plan"]}
    services = {int(r["id_servicio"]): r for r in tables["servicio"]}
    members = {int(r["id_afiliado"]): r for r in tables["afiliado"]}
    enrollments = {int(r["id_inscripcion"]): r for r in tables["inscripcion"]}

    # 2. Catalog counts
    chk.check(
        "Catalog counts (5 countries, 12 branches, 5 plans, 7 services)",
        len(countries) == 5 and len(branches) == 12 and len(plans) == 5 and len(services) == 7,
        f"{len(countries)}, {len(branches)}, {len(plans)}, {len(services)}",
    )
    chk.check(
        "Branch names follow 'CROSS FIT <city>'",
        all(b["nombre"] == f"CROSS FIT {b['ciudad']}" for b in branches.values()),
    )

    # 3. Approximate volumes (+/- 15%)
    def near(actual: int, target: int) -> bool:
        return int(target * 0.85) <= actual <= int(target * 1.15)

    chk.check("Member count ~3,000 (+/-15%)", near(len(members), 3000), str(len(members)))
    chk.check("Enrollment count ~4,000 (+/-15%)", near(len(enrollments), 4000), str(len(enrollments)))
    chk.check(
        "Payment count ~50,000 (+/-15%)",
        near(len(tables["pago_membresia"]), 50000),
        str(len(tables["pago_membresia"])),
    )
    chk.check(
        "Check-in count ~150,000 (+/-15%)",
        near(len(tables["acceso"]), 150000),
        str(len(tables["acceso"])),
    )
    chk.check(
        "Cancellation count ~600 (+/-15%)",
        near(len(tables["cancelacion"]), 600),
        str(len(tables["cancelacion"])),
    )
    chk.check(
        "Survey count ~6,000 (+/-15%)",
        near(len(tables["encuesta"]), 6000),
        str(len(tables["encuesta"])),
    )

    # 4. Date formats and ranges
    member_birth: dict[int, date] = {}
    dates_ok = True
    for mid, r in members.items():
        d = parse_ddmmyyyy(r["fecha_nacimiento"])
        if d is None:
            dates_ok = False
        else:
            member_birth[mid] = d

    enroll_date: dict[int, date] = {}
    has_2023_base = False
    for eid, r in enrollments.items():
        d = parse_ddmmyyyy(r["fecha_inscripcion"])
        if d is None or not (date(2023, 1, 1) <= d <= date(2025, 12, 31)):
            dates_ok = False
        else:
            enroll_date[eid] = d
            if d.year == 2023:
                has_2023_base = True

    cancel_by_enroll: dict[int, date] = {}
    at_most_one_cancel = True
    reasons_ok = True
    dirty_cancel_reasons = 0
    for r in tables["cancelacion"]:
        eid = int(r["id_inscripcion"])
        if eid in cancel_by_enroll:
            at_most_one_cancel = False
        d = parse_ddmmyyyy(r["fecha_cancelacion"])
        if d is None or not (date(2024, 1, 1) <= d <= date(2025, 12, 31)):
            dates_ok = False
        else:
            cancel_by_enroll[eid] = d
        raw_reason = r["motivo"]
        norm_reason = raw_reason.strip().lower()
        if raw_reason == "":
            dirty_cancel_reasons += 1
        elif norm_reason not in VALID_REASONS:
            reasons_ok = False
        elif raw_reason not in VALID_REASONS_EXACT:
            dirty_cancel_reasons += 1

    chk.check("All OLTP dates are valid dd/mm/yyyy in expected years", dates_ok)
    chk.check("2023 enrollment base exists", has_2023_base)
    chk.check("At most one cancellation per enrollment", at_most_one_cancel)
    chk.check("Cancellation reasons are valid after trim/case normalization", reasons_ok)

    # 5. Every member has at least one enrollment & no overlapping enrollments
    enroll_by_member: dict[int, list[dict[str, str]]] = defaultdict(list)
    for r in enrollments.values():
        enroll_by_member[int(r["id_afiliado"])].append(r)

    chk.check(
        "Every member has at least one enrollment",
        len(enroll_by_member) == len(members),
        f"{len(enroll_by_member)}/{len(members)}",
    )

    pase_plan_id = next(pid for pid, p in plans.items() if p["nombre"] == "Pase Diario")
    student_plan_id = next(pid for pid, p in plans.items() if p["nombre"] == "Student")

    no_overlaps = True
    pase_never_cancelled = True
    for mid, elist in enroll_by_member.items():
        elist_sorted = sorted(elist, key=lambda x: enroll_date[int(x["id_inscripcion"])])
        prev_end: date | None = None
        for er in elist_sorted:
            eid = int(er["id_inscripcion"])
            pid = int(er["id_plan"])
            s_d = enroll_date[eid]
            if pid == pase_plan_id and eid in cancel_by_enroll:
                pase_never_cancelled = False
            e_d = s_d if pid == pase_plan_id else cancel_by_enroll.get(eid, date(2025, 12, 31))
            if prev_end is not None and s_d <= prev_end:
                no_overlaps = False
            prev_end = e_d

    chk.check("No member has overlapping enrollments", no_overlaps)
    chk.check("Pase Diario is never cancelled", pase_never_cancelled)

    # 6. Payment rules
    plan_price = {pid: float(p["precio_usd"]) for pid, p in plans.items()}
    payments_ok = True
    pase_payments_count: Counter[int] = Counter()
    oltp_rev_by_ym: defaultdict[tuple[int, int], float] = defaultdict(float)

    for r in tables["pago_membresia"]:
        eid = int(r["id_inscripcion"])
        er = enrollments.get(eid)
        d = parse_ddmmyyyy(r["fecha_pago"])
        amt = float(r["monto_usd"])
        concept = r["concepto"]
        if er is None or d is None or not (date(2024, 1, 1) <= d <= date(2025, 12, 31)):
            payments_ok = False
            continue
        pid = int(er["id_plan"])
        if eid in cancel_by_enroll and d >= cancel_by_enroll[eid]:
            payments_ok = False
        if d < enroll_date[eid]:
            payments_ok = False
        if pid == pase_plan_id:
            if concept != "pase" or amt != 15.0 or d != enroll_date[eid]:
                payments_ok = False
            pase_payments_count[eid] += 1
        else:
            if concept == "matrícula":
                if amt != 40.0 or enroll_date[eid].year < 2024 or d != enroll_date[eid]:
                    payments_ok = False
            elif concept == "cuota":
                if abs(amt - plan_price[pid]) > 0.01:
                    payments_ok = False
            else:
                payments_ok = False
        oltp_rev_by_ym[(d.year, d.month)] += amt

    pase_eids = [eid for eid, er in enrollments.items() if int(er["id_plan"]) == pase_plan_id]
    chk.check(
        "Payment rules (dates, concepts, amounts, no post-cancel payments)",
        payments_ok and all(pase_payments_count[eid] == 1 for eid in pase_eids),
    )

    # 7. Check-in rules (coverage, 5% elsewhere, hours, Student hours, >=10/branch/month)
    ci_covered = True
    ci_hours_ok = True
    ci_elsewhere = 0
    ci_branch_month: Counter[tuple[int, int, int]] = Counter()
    ci_by_year_branch: defaultdict[int, Counter[int]] = defaultdict(Counter)
    ci_by_year_weekday: defaultdict[int, Counter[int]] = defaultdict(Counter)

    for r in tables["acceso"]:
        mid = int(r["id_afiliado"])
        b_id = int(r["id_sede"])
        d = parse_ddmmyyyy(r["fecha_acceso"])
        t_str = r["hora_acceso"]
        if d is None or not (date(2024, 1, 1) <= d <= date(2025, 12, 31)) or not TIME_RE.match(t_str):
            ci_covered = False
            continue

        # Find covering enrollment
        covering = None
        for er in enroll_by_member.get(mid, []):
            eid = int(er["id_inscripcion"])
            pid = int(er["id_plan"])
            s_d = enroll_date[eid]
            if pid == pase_plan_id:
                if d == s_d:
                    covering = er
                    break
            else:
                c_d = cancel_by_enroll.get(eid)
                if s_d <= d and (c_d is None or d < c_d):
                    covering = er
                    break

        if covering is None:
            ci_covered = False
            continue

        if int(covering["id_sede"]) != b_id:
            ci_elsewhere += 1

        hh, mm, ss = (int(x) for x in t_str.split(":"))
        mins = hh * 60 + mm
        if int(covering["id_plan"]) == student_plan_id:
            if not (9 * 60 <= mins <= 16 * 60):
                ci_hours_ok = False
        else:
            if not (6 * 60 <= mins <= 22 * 60):
                ci_hours_ok = False

        ci_branch_month[(d.year, d.month, b_id)] += 1
        ci_by_year_branch[d.year][b_id] += 1
        ci_by_year_weekday[d.year][d.weekday()] += 1

    elsewhere_pct = ci_elsewhere / max(1, len(tables["acceso"]))
    min_ci_bm = min(
        ci_branch_month[(y, m, b_id)]
        for y in (2024, 2025)
        for m in range(1, 13)
        for b_id in branches
    )
    chk.check("Every check-in is covered by an active enrollment on that date", ci_covered)
    chk.check("Check-in hours valid (06:00-22:00, Student 09:00-16:00)", ci_hours_ok)
    chk.check(
        "About 5% of check-ins at non-enrollment branch",
        0.02 <= elsewhere_pct <= 0.10,
        f"{elsewhere_pct:.2%}",
    )
    chk.check("At least 10 check-ins per branch every month", min_ci_bm >= 10, f"min={min_ci_bm}")

    # 8. Surveys
    survey_scores_ok = True
    survey_general = 0
    survey_sat_total = 0
    survey_by_ym: defaultdict[tuple[int, int], list[int]] = defaultdict(list)
    for r in tables["encuesta"]:
        d = parse_ddmmyyyy(r["fecha_encuesta"])
        sc = int(r["puntaje"])
        if d is None or not (date(2024, 1, 1) <= d <= date(2025, 12, 31)) or not (1 <= sc <= 5):
            survey_scores_ok = False
            continue
        if r["id_servicio"] == "":
            survey_general += 1
        if sc >= 4:
            survey_sat_total += 1
        survey_by_ym[(d.year, d.month)].append(sc)

    gen_pct = survey_general / max(1, len(tables["encuesta"]))
    sat_pct = survey_sat_total / max(1, len(tables["encuesta"]))
    month_sat_ok = all(
        0.70 <= sum(1 for s in scs if s >= 4) / len(scs) <= 0.90
        for scs in survey_by_ym.values()
    )
    chk.check("Survey scores 1-5 and dates in 2024-2025", survey_scores_ok)
    chk.check("About 30% general surveys (no id_servicio)", 0.22 <= gen_pct <= 0.38, f"{gen_pct:.2%}")
    chk.check("Overall 4-5 survey share ~80% and each month 70-90%", 0.75 <= sat_pct <= 0.85 and month_sat_ok, f"{sat_pct:.2%}")

    # 9. Dirty data checks in OLTP
    dirty_names = sum(1 for r in members.values() if r["nombre"] != r["nombre"].strip() or r["nombre"].islower() or r["nombre"].isupper())
    dirty_sex = sum(1 for r in members.values() if r["sexo"] not in ("M", "F"))
    non_empty_names = all(r["nombre"].strip() != "" for r in members.values())
    chk.check("Dirty data present in afiliado.nombre, afiliado.sexo, cancelacion.motivo (and nombre never empty)",
              non_empty_names and dirty_names > 0 and dirty_sex > 0 and dirty_cancel_reasons > 0,
              f"names={dirty_names}, sex={dirty_sex}, reasons={dirty_cancel_reasons}")

    # 10. Excel files: structure, dirty data, dedup, min 10 sales/branch/month, P4, P9
    excel_files_ok = True
    seen_tx: set[str] = set()
    dup_rows = 0
    dirty_excel_strings = 0
    total_excel_rows_raw = 0
    excel_amounts_ok = True
    excel_dates_ok = True
    excel_branch_names_norm = {b["nombre"].strip().lower(): b for b in branches.values()}
    excel_service_names_norm = {s["nombre"].strip().lower(): s["nombre"] for s in services.values()}

    sales_branch_month: Counter[tuple[int, int, int]] = Counter()
    excel_rev_by_ym: defaultdict[tuple[int, int], float] = defaultdict(float)
    europa_svc_rows: defaultdict[int, Counter[str]] = defaultdict(Counter)
    europa_svc_usd: defaultdict[int, defaultdict[str, float]] = defaultdict(lambda: defaultdict(float))
    monthly_dedup_counts: list[int] = []

    for year in (2024, 2025):
        for month in range(1, 13):
            fpath = excel_dir / f"ventas_{year}_{month:02d}.xlsx"
            if not fpath.exists():
                excel_files_ok = False
                continue
            wb = load_workbook(fpath, read_only=True, data_only=True)
            if tuple(wb.sheetnames) != EXCEL_SHEETS:
                excel_files_ok = False
                wb.close()
                continue

            month_dedup = 0
            for s_name in EXCEL_SHEETS:
                ws = wb[s_name]
                rows_iter = ws.iter_rows(values_only=True)
                try:
                    hdr = list(next(rows_iter))
                except StopIteration:
                    excel_files_ok = False
                    continue
                if hdr != EXCEL_COLUMNS:
                    excel_files_ok = False
                    continue

                for row in rows_iter:
                    total_excel_rows_raw += 1
                    tx_id, d_str, raw_branch, mem_id, raw_svc, detail, qty, unit_p, tot = row
                    if not isinstance(tx_id, str) or not tx_id:
                        excel_files_ok = False
                        continue
                    if tx_id in seen_tx:
                        dup_rows += 1
                        continue
                    seen_tx.add(tx_id)
                    month_dedup += 1

                    d = parse_ddmmyyyy(str(d_str))
                    if d is None or d.year != year or d.month != month:
                        excel_dates_ok = False
                        continue

                    b_str = str(raw_branch)
                    s_str = str(raw_svc)
                    b_norm = b_str.strip().lower()
                    s_norm = s_str.strip().lower()
                    if b_str != b_str.strip() or b_str != excel_branch_names_norm.get(b_norm, {}).get("nombre", ""):
                        dirty_excel_strings += 1
                    if s_str != s_str.strip() or s_str != excel_service_names_norm.get(s_norm, ""):
                        dirty_excel_strings += 1

                    b_rec = excel_branch_names_norm.get(b_norm)
                    svc_canon = excel_service_names_norm.get(s_norm)
                    if b_rec is None or svc_canon is None:
                        excel_files_ok = False
                        continue

                    if mem_id is not None and str(mem_id).strip() != "" and int(mem_id) not in members:
                        excel_files_ok = False

                    if abs(float(tot) - float(qty) * float(unit_p)) > 0.01:
                        excel_amounts_ok = False

                    b_id = int(b_rec["id_sede"])
                    c_id = int(b_rec["id_pais"])
                    continent = countries[c_id]["continente"]
                    sales_branch_month[(year, month, b_id)] += 1
                    excel_rev_by_ym[(year, month)] += float(tot)

                    if continent == "Europa":
                        europa_svc_rows[year][svc_canon] += 1
                        europa_svc_usd[year][svc_canon] += float(tot)

            monthly_dedup_counts.append(month_dedup)
            wb.close()

    min_sales_bm = min(
        sales_branch_month[(y, m, b_id)]
        for y in (2024, 2025)
        for m in range(1, 13)
        for b_id in branches
    )
    chk.check("All 24 Excel files exist with exact sheets and columns", excel_files_ok)
    chk.check("Excel dates valid dd/mm/yyyy inside each file's month", excel_dates_ok)
    chk.check("Excel total_usd == cantidad * precio_unitario", excel_amounts_ok)
    chk.check(
        "Excel dirty strings and ~1% duplicate rows present",
        dirty_excel_strings > 0 and dup_rows > 0,
        f"dirty_strings={dirty_excel_strings}, dups={dup_rows}/{total_excel_rows_raw}",
    )
    chk.check("At least 10 sales per branch every month", min_sales_bm >= 10, f"min={min_sales_bm}")

    # 11. Seeded results (must hold in 2024 and 2025 separately, no ties)
    america_branches = {bid for bid, b in branches.items() if countries[int(b["id_pais"])]["continente"] == "América"}
    miami_id = next(bid for bid, b in branches.items() if b["nombre"] == "CROSS FIT Miami")

    p1_ok = True
    for y in (2024, 2025):
        ranked = sorted(((ci_by_year_branch[y][bid], bid) for bid in america_branches), reverse=True)
        if ranked[0][1] != miami_id or ranked[0][0] <= ranked[1][0]:
            p1_ok = False
    chk.check("P1: CROSS FIT Miami leads América check-ins in 2024 and 2025", p1_ok)

    p2_ok = True
    for y in (2024, 2025):
        ranked = sorted(((ci_by_year_weekday[y][wd], wd) for wd in range(7)), reverse=True)
        if ranked[0][1] != 0 or ranked[0][0] <= ranked[1][0]:
            p2_ok = False
    chk.check("P2: Monday is the weekday with most check-ins in 2024 and 2025", p2_ok)

    # P3: Active = latest non-Pase-Diario enrollment has no cancellation.
    # Continent = branch of the member's most recent enrollment (any plan).
    ages_by_cont: defaultdict[str, list[int]] = defaultdict(list)
    cutoff = date(2025, 12, 31)
    for mid, elist in enroll_by_member.items():
        elist_sorted = sorted(elist, key=lambda x: (enroll_date[int(x["id_inscripcion"])], int(x["id_inscripcion"])))
        latest_any = elist_sorted[-1]
        continent = countries[int(branches[int(latest_any["id_sede"])]["id_pais"])]["continente"]

        non_pase = [er for er in elist_sorted if int(er["id_plan"]) != pase_plan_id]
        if not non_pase:
            continue
        latest_non_pase = non_pase[-1]
        if int(latest_non_pase["id_inscripcion"]) in cancel_by_enroll:
            continue

        bd = member_birth[mid]
        age = cutoff.year - bd.year - ((cutoff.month, cutoff.day) < (bd.month, bd.day))
        ages_by_cont[continent].append(age)

    avg_am = sum(ages_by_cont["América"]) / len(ages_by_cont["América"])
    avg_eu = sum(ages_by_cont["Europa"]) / len(ages_by_cont["Europa"])
    chk.check(
        "P3: Active member avg age at 31/12/2025 is ~31 (América) and ~36 (Europa)",
        30.0 <= avg_am <= 32.0 and 35.0 <= avg_eu <= 37.0,
        f"América={avg_am:.2f}, Europa={avg_eu:.2f}",
    )

    # P4: in Europa, Cafetería is first both in number of sale rows and in total_usd
    p4_ok = True
    for y in (2024, 2025):
        r_rows = sorted(((cnt, svc) for svc, cnt in europa_svc_rows[y].items()), reverse=True)
        r_usd = sorted(((amt, svc) for svc, amt in europa_svc_usd[y].items()), reverse=True)
        if r_rows[0][1] != "Cafetería" or r_rows[0][0] <= r_rows[1][0]:
            p4_ok = False
        if r_usd[0][1] != "Cafetería" or r_usd[0][0] <= r_usd[1][0]:
            p4_ok = False
    chk.check("P4: In Europa, Cafetería is #1 in rows and total_usd in 2024 and 2025", p4_ok)

    # P5: by number of enrollments dated in the year, Black is first and Corporativo last
    p5_ok = True
    for y in (2024, 2025):
        cnts: Counter[str] = Counter()
        for eid, er in enrollments.items():
            if enroll_date[eid].year == y:
                cnts[plans[int(er["id_plan"])]["nombre"]] += 1
        ranked = sorted(((cnt, name) for name, cnt in cnts.items()), reverse=True)
        if ranked[0][1] != "Black" or ranked[0][0] <= ranked[1][0]:
            p5_ok = False
        if ranked[-1][1] != "Corporativo" or ranked[-1][0] >= ranked[-2][0]:
            p5_ok = False
    chk.check("P5: Black is #1 and Corporativo is last by enrollments in 2024 and 2025", p5_ok)

    # P9: total revenue (all payments + all sales) is highest in January and lowest in December
    p9_ok = True
    for y in (2024, 2025):
        totals = [(oltp_rev_by_ym[(y, m)] + excel_rev_by_ym[(y, m)], m) for m in range(1, 13)]
        totals_sorted = sorted(totals, reverse=True)
        if totals_sorted[0][1] != 1 or totals_sorted[0][0] <= totals_sorted[1][0]:
            p9_ok = False
        if totals_sorted[-1][1] != 12 or totals_sorted[-1][0] >= totals_sorted[-2][0]:
            p9_ok = False
    chk.check("P9: Total revenue highest in January and lowest in December in 2024 and 2025", p9_ok)

    if chk.failures > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
