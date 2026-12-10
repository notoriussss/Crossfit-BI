"""Synthetic data generator for the CROSS FIT BI project.

Generates:
- 10 CSV files in data/oltp/ for the crossfit_transaccional PostgreSQL database
- 24 monthly Excel workbooks in data/excel/ (ventas_2024_01.xlsx .. ventas_2025_12.xlsx)

Uses a fixed random seed (default 42, configurable via --seed) so every run is
100% deterministic and independent of the current date or hash randomization.
"""

from __future__ import annotations

import argparse
import calendar
import csv
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
import random

from openpyxl import Workbook


# ---------------------------------------------------------------------------
# Catalogs (aligned with docs/markdown/03-source-model.md Appendix B)
# ---------------------------------------------------------------------------

COUNTRIES = [
    (1, "Estados Unidos", "América"),
    (2, "Colombia", "América"),
    (3, "Brasil", "América"),
    (4, "España", "Europa"),
    (5, "Alemania", "Europa"),
]

# (branch_id, country_id, name, city, continent, member_weight, checkin_mult)
BRANCHES = [
    (1, 1, "CROSS FIT Miami", "Miami", "América", 2.1, 1.25),
    (2, 1, "CROSS FIT Nueva York", "Nueva York", "América", 1.2, 1.00),
    (3, 1, "CROSS FIT Los Ángeles", "Los Ángeles", "América", 1.1, 1.00),
    (4, 2, "CROSS FIT Bogotá", "Bogotá", "América", 1.0, 1.00),
    (5, 2, "CROSS FIT Medellín", "Medellín", "América", 0.9, 1.00),
    (6, 3, "CROSS FIT São Paulo", "São Paulo", "América", 1.1, 1.00),
    (7, 3, "CROSS FIT Río de Janeiro", "Río de Janeiro", "América", 0.9, 1.00),
    (8, 4, "CROSS FIT Madrid", "Madrid", "Europa", 1.2, 1.00),
    (9, 4, "CROSS FIT Barcelona", "Barcelona", "Europa", 1.1, 1.00),
    (10, 4, "CROSS FIT Valencia", "Valencia", "Europa", 0.9, 1.00),
    (11, 5, "CROSS FIT Berlín", "Berlín", "Europa", 1.0, 1.00),
    (12, 5, "CROSS FIT Múnich", "Múnich", "Europa", 0.9, 1.00),
]

# (plan_id, name, price_usd, includes_pool, restricted_hours, demand_weight)
PLANS = [
    (1, "Black", 90.00, True, False, 0.34),
    (2, "Platinum", 65.00, True, False, 0.24),
    (3, "Student", 35.00, False, True, 0.18),
    (4, "Corporativo", 55.00, False, False, 0.08),
    (5, "Pase Diario", 15.00, True, False, 0.16),
]

PASE_DIARIO_ID = 5
STUDENT_PLAN_ID = 3
MATRICULA_USD = 40.00
PASE_USD = 15.00

SERVICES = [
    (1, "Spa"),
    (2, "Nutrición"),
    (3, "Cafetería"),
    (4, "Tienda"),
    (5, "Guardería"),
    (6, "Piscina"),
    (7, "Fisioterapia"),
]

CANCELLATION_REASONS = [
    "Precio",
    "Competencia low cost",
    "Mudanza",
    "Salud",
    "Falta de tiempo",
    "Mala atención",
]

# Monthly seasonality index (same pattern for the whole chain)
MONTHLY_SEASONALITY = {
    1: 1.60,
    2: 1.20,
    3: 1.00,
    4: 1.00,
    5: 1.00,
    6: 0.75,
    7: 0.75,
    8: 0.75,
    9: 1.35,
    10: 1.00,
    11: 1.00,
    12: 0.55,
}

# Monthly freeze probability on cuota payments to reinforce Jan peak / Dec trough
MONTHLY_FREEZE_PROB = {
    1: 0.02,
    2: 0.08,
    3: 0.14,
    4: 0.14,
    5: 0.14,
    6: 0.28,
    7: 0.28,
    8: 0.28,
    9: 0.18,  # high enough that January stays above September in both years
    10: 0.14,
    11: 0.14,
    12: 0.45,
}

# Weekday weights: Monday (0) is clearly highest chain-wide
WEEKDAY_WEIGHTS = [1.45, 1.15, 1.10, 1.05, 0.95, 0.80, 0.50]

FIRST_NAMES_M = [
    "Carlos", "Juan", "Mateo", "Santiago", "Sebastián", "Alejandro", "Diego",
    "Daniel", "Lucas", "Gabriel", "Nicolás", "Andrés", "Javier", "Miguel",
    "Pablo", "Fernando", "Luis", "David", "Tomás", "Emilio",
]
FIRST_NAMES_F = [
    "María", "Sofía", "Valentina", "Camila", "Lucía", "Martina", "Paula",
    "Isabella", "Elena", "Valeria", "Daniela", "Gabriela", "Ana", "Laura",
    "Carolina", "Mariana", "Natalia", "Claudia", "Andrea", "Victoria",
]
LAST_NAMES = [
    "García", "Rodríguez", "Martínez", "López", "González", "Pérez", "Sánchez",
    "Ramírez", "Torres", "Flores", "Rivera", "Gómez", "Díaz", "Cruz",
    "Morales", "Reyes", "Ortiz", "Silva", "Vargas", "Castro", "Mendoza",
    "Rojas", "Herrera", "Medina", "Navarro",
]

# Excel catalog items: service -> list of (detail, unit_price)
EXCEL_ITEMS = {
    "Cafetería": [
        ("Batido de proteína", 6.50),
        ("Café americano", 3.00),
        ("Bowl proteico", 11.00),
        ("Agua mineral", 2.00),
        ("Barrita energética", 3.50),
        ("Jugo verde", 5.50),
    ],
    "Tienda": [
        ("Camiseta CrossFit", 28.00),
        ("Muñequeras", 15.00),
        ("Cuerda de saltar", 22.00),
        ("Botella térmica", 24.00),
        ("Calleras", 18.00),
        ("Magnesio líquido", 12.00),
    ],
    "Spa": [
        ("Masaje deportivo", 45.00),
        ("Sauna y crioterapia", 30.00),
    ],
    "Nutrición": [
        ("Consulta nutricional", 40.00),
        ("Plan alimenticio", 50.00),
    ],
    "Guardería": [
        ("Hora de guardería", 10.00),
        ("Bono día guardería", 25.00),
    ],
    "Piscina": [
        ("Sesión nado libre", 12.00),
        ("Clase natación", 20.00),
    ],
    "Fisioterapia": [
        ("Sesión fisioterapia", 45.00),
        ("Evaluación biomecánica", 55.00),
    ],
}

OTHER_SERVICES = ["Spa", "Nutrición", "Guardería", "Piscina", "Fisioterapia"]

START_2023 = date(2023, 1, 1)
END_2023 = date(2023, 12, 31)
START_2024 = date(2024, 1, 1)
END_2025 = date(2025, 12, 31)


@dataclass
class Member:
    member_id: int
    name: str
    sex: str
    birth_date: date
    home_branch_id: int
    continent: str


@dataclass
class Enrollment:
    enrollment_id: int
    member_id: int
    plan_id: int
    branch_id: int
    enrollment_date: date
    cancel_date: date | None = None
    cancel_reason: str | None = None


def fmt_date(d: date) -> str:
    return f"{d.day:02d}/{d.month:02d}/{d.year:04d}"


def random_date_in_month(rng: random.Random, year: int, month: int) -> date:
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, rng.randint(1, last_day))


def dirty_text(rng: random.Random, value: str, allow_empty: bool = False) -> str:
    """Introduce realistic ETL dirty-data artifacts (~2% rate caller-controlled)."""
    if allow_empty and rng.random() < 0.25:
        return ""
    mode = rng.choice(["upper", "lower", "spaces", "both"])
    if mode == "upper":
        return value.upper()
    if mode == "lower":
        return value.lower()
    if mode == "spaces":
        return f"  {value} "
    return f" {value.lower()}  "


def build_month_pool(year_start: int, year_end: int) -> tuple[list[tuple[int, int]], list[float]]:
    months = []
    weights = []
    for y in range(year_start, year_end + 1):
        for m in range(1, 13):
            months.append((y, m))
            weights.append(MONTHLY_SEASONALITY[m])
    return months, weights


def generate_members(rng: random.Random, count: int = 3000) -> list[Member]:
    branch_ids = [b[0] for b in BRANCHES]
    branch_weights = [b[5] for b in BRANCHES]
    branch_continent = {b[0]: b[4] for b in BRANCHES}

    members: list[Member] = []
    for mid in range(1, count + 1):
        branch_id = rng.choices(branch_ids, weights=branch_weights, k=1)[0]
        continent = branch_continent[branch_id]
        sex = rng.choice(["M", "F"])
        first = rng.choice(FIRST_NAMES_M if sex == "M" else FIRST_NAMES_F)
        last1 = rng.choice(LAST_NAMES)
        last2 = rng.choice(LAST_NAMES)
        name = f"{first} {last1} {last2}"

        # P3: target ~31 in América, ~36 in Europa at 31/12/2025
        mean_age = 31.0 if continent == "América" else 36.0
        max_age = 58 if continent == "América" else 64
        age = max(18, min(max_age, round(rng.gauss(mean_age, 5.2))))
        birth_year = 2025 - age
        birth_month = rng.randint(1, 12)
        birth_day = rng.randint(1, calendar.monthrange(birth_year, birth_month)[1])
        birth_date = date(birth_year, birth_month, birth_day)

        members.append(Member(mid, name, sex, birth_date, branch_id, continent))
    return members


def generate_enrollments_and_cancellations(
    rng: random.Random,
    members: list[Member],
) -> tuple[list[Enrollment], dict[int, list[Enrollment]]]:
    """Create ~4,000 non-overlapping enrollments and ~600 cancellations."""
    plan_ids_all = [p[0] for p in PLANS]
    plan_weights_all = [p[5] for p in PLANS]
    plan_ids_monthly = [p[0] for p in PLANS if p[0] != PASE_DIARIO_ID]
    plan_weights_monthly = [p[5] for p in PLANS if p[0] != PASE_DIARIO_ID]

    months_24_25, month_weights_24_25 = build_month_pool(2024, 2025)
    months_23, month_weights_23 = build_month_pool(2023, 2023)

    enrollments: list[Enrollment] = []
    by_member: dict[int, list[Enrollment]] = {m.member_id: [] for m in members}
    eid = 1

    # Shuffle member order deterministically for cohort assignment
    member_order = list(members)
    rng.shuffle(member_order)

    # Cohort A: 1,700 base members enrolled in 2023 (monthly plans only)
    cohort_2023 = member_order[:1700]
    cohort_24_25 = member_order[1700:]

    for m in cohort_2023:
        ym = rng.choices(months_23, weights=month_weights_23, k=1)[0]
        e_date = random_date_in_month(rng, ym[0], ym[1])
        plan_id = rng.choices(plan_ids_monthly, weights=plan_weights_monthly, k=1)[0]
        e = Enrollment(eid, m.member_id, plan_id, m.home_branch_id, e_date)
        eid += 1

        # ~22% of 2023 cohort cancels in 2024-2025
        if rng.random() < 0.22:
            c_ym = rng.choices(months_24_25, weights=month_weights_24_25, k=1)[0]
            c_date = random_date_in_month(rng, c_ym[0], c_ym[1])
            e.cancel_date = c_date
            e.cancel_reason = rng.choice(CANCELLATION_REASONS)

        enrollments.append(e)
        by_member[m.member_id].append(e)

        # ~40% of cancelled 2023 members re-enroll later in 2024-2025
        if e.cancel_date is not None and e.cancel_date <= date(2025, 11, 15) and rng.random() < 0.40:
            gap = rng.randint(5, 90)
            re_date = e.cancel_date + timedelta(days=gap)
            if re_date <= END_2025:
                re_plan = rng.choices(plan_ids_all, weights=plan_weights_all, k=1)[0]
                e2 = Enrollment(eid, m.member_id, re_plan, m.home_branch_id, re_date)
                eid += 1
                if re_plan != PASE_DIARIO_ID and re_date <= date(2025, 10, 15) and rng.random() < 0.12:
                    c_gap = rng.randint(30, 180)
                    c2_date = min(END_2025, re_date + timedelta(days=c_gap))
                    if c2_date > re_date:
                        e2.cancel_date = c2_date
                        e2.cancel_reason = rng.choice(CANCELLATION_REASONS)
                enrollments.append(e2)
                by_member[m.member_id].append(e2)

    # Cohort B: 1,600 new members in 2024-2025
    for m in cohort_24_25:
        ym = rng.choices(months_24_25, weights=month_weights_24_25, k=1)[0]
        e_date = random_date_in_month(rng, ym[0], ym[1])
        plan_id = rng.choices(plan_ids_all, weights=plan_weights_all, k=1)[0]
        e = Enrollment(eid, m.member_id, plan_id, m.home_branch_id, e_date)
        eid += 1

        if plan_id != PASE_DIARIO_ID and e_date <= date(2025, 11, 15) and rng.random() < 0.22:
            max_days = (END_2025 - e_date).days
            if max_days >= 15:
                c_date = e_date + timedelta(days=rng.randint(15, max_days))
                e.cancel_date = c_date
                e.cancel_reason = rng.choice(CANCELLATION_REASONS)

        enrollments.append(e)
        by_member[m.member_id].append(e)

        # Follow-up enrollments for Pase Diario visitors or cancelled members
        # to reach ~4,000 total enrollments without any overlap
        cur_end = e.enrollment_date if e.plan_id == PASE_DIARIO_ID else e.cancel_date
        if cur_end is not None and cur_end <= date(2025, 11, 20):
            # Up to 2 additional Pase Diarios or 1 monthly conversion
            repeats = rng.randint(1, 3) if e.plan_id == PASE_DIARIO_ID else (1 if rng.random() < 0.35 else 0)
            for _ in range(repeats):
                if cur_end >= date(2025, 12, 20):
                    break
                gap = rng.randint(3, 75)
                next_date = cur_end + timedelta(days=gap)
                if next_date > END_2025:
                    break
                next_plan = rng.choices(plan_ids_all, weights=plan_weights_all, k=1)[0]
                en = Enrollment(eid, m.member_id, next_plan, m.home_branch_id, next_date)
                eid += 1
                if next_plan != PASE_DIARIO_ID and next_date <= date(2025, 11, 15) and rng.random() < 0.15:
                    max_d = (END_2025 - next_date).days
                    if max_d >= 15:
                        en.cancel_date = next_date + timedelta(days=rng.randint(15, max_d))
                        en.cancel_reason = rng.choice(CANCELLATION_REASONS)
                enrollments.append(en)
                by_member[m.member_id].append(en)
                cur_end = en.enrollment_date if en.plan_id == PASE_DIARIO_ID else en.cancel_date
                if cur_end is None:
                    break

    return enrollments, by_member


def generate_payments(
    rng: random.Random,
    enrollments: list[Enrollment],
) -> list[tuple[int, int, str, str, str]]:
    """Generate ~50,000 membership_payment rows dated strictly inside 2024-2025."""
    plan_price = {p[0]: p[2] for p in PLANS}
    payments: list[tuple[int, int, str, str, str]] = []
    pid = 1

    for e in enrollments:
        if e.plan_id == PASE_DIARIO_ID:
            payments.append((pid, e.enrollment_id, fmt_date(e.enrollment_date), "pase", f"{PASE_USD:.2f}"))
            pid += 1
            continue

        # Matrícula only if enrolled in 2024-2025
        if e.enrollment_date >= START_2024:
            payments.append((pid, e.enrollment_id, fmt_date(e.enrollment_date), "matrícula", f"{MATRICULA_USD:.2f}"))
            pid += 1

        # Monthly cuotas in 2024-2025 while active
        price = plan_price[e.plan_id]
        for year in (2024, 2025):
            for month in range(1, 13):
                last_day = calendar.monthrange(year, month)[1]
                month_start = date(year, month, 1)
                month_end = date(year, month, last_day)

                if e.enrollment_date > month_end:
                    continue
                if e.cancel_date is not None and e.cancel_date <= month_start:
                    continue

                # Determine a valid payment day inside [max(e_date, month_start), min(cancel-1, month_end)]
                min_day = e.enrollment_date.day if (e.enrollment_date.year == year and e.enrollment_date.month == month) else 1
                if e.cancel_date is not None and e.cancel_date.year == year and e.cancel_date.month == month:
                    max_day = e.cancel_date.day - 1
                else:
                    max_day = last_day

                if min_day > max_day:
                    continue

                # Seasonal freeze probability to keep revenue seasonal
                if rng.random() < MONTHLY_FREEZE_PROB[month]:
                    continue

                pay_day = min(max_day, max(min_day, min(e.enrollment_date.day, last_day)))
                pay_date = date(year, month, pay_day)
                payments.append((pid, e.enrollment_id, fmt_date(pay_date), "cuota", f"{price:.2f}"))
                pid += 1

    return payments


def generate_check_ins(
    rng: random.Random,
    enrollments: list[Enrollment],
    target_total: int = 150000,
) -> list[tuple[int, int, int, str, str]]:
    """Generate ~150,000 check-ins covered by enrollments, with P1/P2/seasonality."""
    all_branch_ids = [b[0] for b in BRANCHES]
    branch_checkin_mult = {b[0]: b[6] for b in BRANCHES}

    # Precompute daily weights across 2024-2025
    all_days: list[date] = []
    cur = START_2024
    while cur <= END_2025:
        all_days.append(cur)
        cur += timedelta(days=1)

    day_index = {d: i for i, d in enumerate(all_days)}
    day_weights = [
        MONTHLY_SEASONALITY[d.month] * WEEKDAY_WEIGHTS[d.weekday()]
        for d in all_days
    ]

    check_ins: list[tuple[int, int, int, str, str]] = []
    cid = 1

    # 1. Pase Diario: 1 check-in on enrollment_date
    pase_count = 0
    active_ranges: list[tuple[Enrollment, int, int, float]] = []
    total_weight_sum = 0.0

    for e in enrollments:
        if e.plan_id == PASE_DIARIO_ID:
            b_id = e.branch_id if rng.random() < 0.95 else rng.choice([b for b in all_branch_ids if b != e.branch_id])
            hour = rng.randint(6, 21)
            minute = rng.randint(0, 59)
            second = rng.randint(0, 59)
            check_ins.append((cid, e.member_id, b_id, fmt_date(e.enrollment_date), f"{hour:02d}:{minute:02d}:{second:02d}"))
            cid += 1
            pase_count += 1
        else:
            s_date = max(e.enrollment_date, START_2024)
            e_date = (e.cancel_date - timedelta(days=1)) if e.cancel_date is not None else END_2025
            e_date = min(e_date, END_2025)
            if s_date <= e_date:
                i0 = day_index[s_date]
                i1 = day_index[e_date]
                w_sum = sum(day_weights[i0 : i1 + 1]) * branch_checkin_mult[e.branch_id]
                active_ranges.append((e, i0, i1, w_sum))
                total_weight_sum += w_sum

    remaining_target = max(1, target_total - pase_count)

    # Track monthly counts per branch to guarantee >= 10 check-ins per branch per month
    branch_month_counts: dict[tuple[int, int, int], int] = {
        (y, m, b_id): 0
        for y in (2024, 2025)
        for m in range(1, 13)
        for b_id in all_branch_ids
    }
    for row in check_ins:
        d_parts = row[3].split("/")
        branch_month_counts[(int(d_parts[2]), int(d_parts[1]), row[2])] += 1

    for e, i0, i1, w_sum in active_ranges:
        expected = remaining_target * (w_sum / total_weight_sum)
        n_ci = int(expected) + (1 if rng.random() < (expected - int(expected)) else 0)
        if n_ci <= 0:
            continue

        slice_days = all_days[i0 : i1 + 1]
        slice_weights = day_weights[i0 : i1 + 1]
        sampled_days = rng.choices(slice_days, weights=slice_weights, k=n_ci)
        other_branches = [b for b in all_branch_ids if b != e.branch_id]

        for d in sampled_days:
            b_id = e.branch_id if rng.random() < 0.95 else rng.choice(other_branches)
            if e.plan_id == STUDENT_PLAN_ID:
                hour = rng.randint(9, 15)
            else:
                hour = rng.randint(6, 21)
            minute = rng.randint(0, 59)
            second = rng.randint(0, 59)
            check_ins.append((cid, e.member_id, b_id, fmt_date(d), f"{hour:02d}:{minute:02d}:{second:02d}"))
            cid += 1
            branch_month_counts[(d.year, d.month, b_id)] += 1

    # Safety top-up if any (year, month, branch) is below 10
    for (y, m, b_id), cnt in branch_month_counts.items():
        if cnt >= 10:
            continue
        m_start = date(y, m, 1)
        m_end = date(y, m, calendar.monthrange(y, m)[1])
        candidates = [
            (e, max(all_days[i0], m_start), min(all_days[i1], m_end))
            for e, i0, i1, _ in active_ranges
            if e.branch_id == b_id and all_days[i0] <= m_end and all_days[i1] >= m_start
        ]
        while cnt < 10 and candidates:
            e, d0, d1 = rng.choice(candidates)
            d = d0 + timedelta(days=rng.randint(0, (d1 - d0).days))
            hour = rng.randint(9, 15) if e.plan_id == STUDENT_PLAN_ID else rng.randint(6, 21)
            check_ins.append((cid, e.member_id, b_id, fmt_date(d), f"{hour:02d}:{rng.randint(0,59):02d}:{rng.randint(0,59):02d}"))
            cid += 1
            cnt += 1

    return check_ins


def generate_surveys(
    rng: random.Random,
    members: list[Member],
    by_member: dict[int, list[Enrollment]],
    target_total: int = 6000,
) -> list[tuple[int, int, int, str, str, int]]:
    """Generate ~6,000 surveys (score 1-5, ~30% general, ~80% 4-5 overall and 70-90% per month)."""
    service_ids = [s[0] for s in SERVICES]
    surveys: list[tuple[int, int, int, str, str, int]] = []
    sid = 1
    per_month = target_total // 24

    for year in (2024, 2025):
        for month in range(1, 13):
            last_day = calendar.monthrange(year, month)[1]
            m_end = date(year, month, last_day)
            eligible = [m for m in members if by_member[m.member_id][0].enrollment_date <= m_end]

            for _ in range(per_month):
                m = rng.choice(eligible)
                first_d = max(START_2024, by_member[m.member_id][0].enrollment_date)
                min_day = first_d.day if (first_d.year == year and first_d.month == month) else 1
                s_date = date(year, month, rng.randint(min_day, last_day))
                svc_id = "" if rng.random() < 0.30 else str(rng.choice(service_ids))

                # 80% satisfied (4 or 5)
                r = rng.random()
                if r < 0.45:
                    score = 5
                elif r < 0.80:
                    score = 4
                elif r < 0.90:
                    score = 3
                elif r < 0.96:
                    score = 2
                else:
                    score = 1

                surveys.append((sid, m.member_id, m.home_branch_id, svc_id, fmt_date(s_date), score))
                sid += 1

    return surveys


def write_csv(path: Path, header: list[str], rows: list[tuple | list]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def generate_excel_files(
    rng: random.Random,
    members: list[Member],
    by_member: dict[int, list[Enrollment]],
    excel_dir: Path,
) -> None:
    """Generate 24 monthly Excel workbooks with Cafeteria, Tienda, Agendas sheets."""
    excel_dir.mkdir(parents=True, exist_ok=True)
    branch_info = {b[0]: (b[2], b[4]) for b in BRANCHES}
    branch_ids = [b[0] for b in BRANCHES]
    branch_weights = [b[5] for b in BRANCHES]

    base_rows_per_month = 1600
    headers = [
        "id_transaccion", "fecha", "sede", "id_afiliado",
        "servicio", "detalle", "cantidad", "precio_unitario", "total_usd",
    ]

    for year in (2024, 2025):
        for month in range(1, 13):
            last_day = calendar.monthrange(year, month)[1]
            m_end = date(year, month, last_day)
            eligible_members = [m.member_id for m in members if by_member[m.member_id][0].enrollment_date <= m_end]

            n_rows = round(base_rows_per_month * MONTHLY_SEASONALITY[month])
            sheet_rows: dict[str, list[list]] = {
                "Cafeteria": [],
                "Tienda": [],
                "Agendas": [],
            }

            tx_seq = 1

            def make_row(b_id: int, force_service: str | None = None) -> tuple[str, list]:
                nonlocal tx_seq
                b_name, continent = branch_info[b_id]
                d = date(year, month, rng.randint(1, last_day))
                mem_id = None if rng.random() < 0.20 else rng.choice(eligible_members)

                if force_service is not None:
                    svc = force_service
                else:
                    # P4: In Europa, Cafetería dominates both row count and total_usd
                    if continent == "Europa":
                        cat_choice = rng.choices(["Cafetería", "Tienda", "Agendas"], weights=[0.65, 0.12, 0.23], k=1)[0]
                    else:
                        cat_choice = rng.choices(["Cafetería", "Tienda", "Agendas"], weights=[0.50, 0.20, 0.30], k=1)[0]
                    svc = rng.choice(OTHER_SERVICES) if cat_choice == "Agendas" else cat_choice

                detail, unit_price = rng.choice(EXCEL_ITEMS[svc])
                qty = rng.choices([1, 2, 3, 4], weights=[0.62, 0.25, 0.09, 0.04], k=1)[0]
                total_usd = round(qty * unit_price, 2)
                tx_id = f"TX-{year}{month:02d}-{tx_seq:05d}"
                tx_seq += 1

                # ~1% dirty branch/service strings (spaces / wrong case)
                out_branch = dirty_text(rng, b_name, allow_empty=False) if rng.random() < 0.01 else b_name
                out_svc = dirty_text(rng, svc, allow_empty=False) if rng.random() < 0.01 else svc

                sheet_name = "Cafeteria" if svc == "Cafetería" else ("Tienda" if svc == "Tienda" else "Agendas")
                row = [tx_id, fmt_date(d), out_branch, mem_id, out_svc, detail, qty, unit_price, total_usd]
                return sheet_name, row

            # Guarantee at least 10 clean sales per branch per month
            for b_id in branch_ids:
                for _ in range(10):
                    s_name, row = make_row(b_id)
                    sheet_rows[s_name].append(row)

            remaining = max(0, n_rows - len(branch_ids) * 10)
            for _ in range(remaining):
                b_id = rng.choices(branch_ids, weights=branch_weights, k=1)[0]
                s_name, row = make_row(b_id)
                sheet_rows[s_name].append(row)

            # ~1% exact duplicated rows (same transaction_id)
            for s_name, rows in sheet_rows.items():
                n_dups = max(1, round(len(rows) * 0.01)) if rows else 0
                if rows:
                    dups = [list(rng.choice(rows)) for _ in range(n_dups)]
                    rows.extend(dups)
                    rng.shuffle(rows)

            wb = Workbook()
            first_sheet = True
            for s_name in ("Cafeteria", "Tienda", "Agendas"):
                ws = wb.active if first_sheet else wb.create_sheet(title=s_name)
                if first_sheet:
                    ws.title = s_name
                    first_sheet = False
                ws.append(headers)
                for row in sheet_rows[s_name]:
                    ws.append(row)

            out_path = excel_dir / f"ventas_{year}_{month:02d}.xlsx"
            wb.save(out_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic OLTP CSVs and Excel sales files.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed (default: 42)")
    args = parser.parse_args()

    rng = random.Random(args.seed)
    repo_root = Path(__file__).resolve().parent.parent
    oltp_dir = repo_root / "data" / "oltp"
    excel_dir = repo_root / "data" / "excel"

    members = generate_members(rng, count=3000)
    enrollments, by_member = generate_enrollments_and_cancellations(rng, members)
    payments = generate_payments(rng, enrollments)
    check_ins = generate_check_ins(rng, enrollments, target_total=150000)
    surveys = generate_surveys(rng, members, by_member, target_total=6000)

    # Apply ~2% dirty data to PostgreSQL tables (member.name, member.sex, cancellation.reason)
    member_rows = []
    for m in members:
        out_name = dirty_text(rng, m.name, allow_empty=False) if rng.random() < 0.015 else m.name
        out_sex = dirty_text(rng, m.sex, allow_empty=True) if rng.random() < 0.025 else m.sex
        member_rows.append((m.member_id, out_name, out_sex, fmt_date(m.birth_date)))

    enrollment_rows = [
        (e.enrollment_id, e.member_id, e.plan_id, e.branch_id, fmt_date(e.enrollment_date))
        for e in enrollments
    ]

    cancellation_rows = []
    cid = 1
    for e in enrollments:
        if e.cancel_date is not None:
            reason = e.cancel_reason or "Precio"
            out_reason = dirty_text(rng, reason, allow_empty=True) if rng.random() < 0.03 else reason
            cancellation_rows.append((cid, e.enrollment_id, fmt_date(e.cancel_date), out_reason))
            cid += 1

    # Write 10 OLTP CSVs
    write_csv(oltp_dir / "pais.csv", ["id_pais", "nombre", "continente"], COUNTRIES)
    write_csv(
        oltp_dir / "sede.csv",
        ["id_sede", "id_pais", "nombre", "ciudad"],
        [(b[0], b[1], b[2], b[3]) for b in BRANCHES],
    )
    write_csv(
        oltp_dir / "plan.csv",
        ["id_plan", "nombre", "precio_usd", "incluye_piscina", "horario_restringido"],
        [
            (p[0], p[1], f"{p[2]:.2f}", "true" if p[3] else "false", "true" if p[4] else "false")
            for p in PLANS
        ],
    )
    write_csv(oltp_dir / "servicio.csv", ["id_servicio", "nombre"], SERVICES)
    write_csv(oltp_dir / "afiliado.csv", ["id_afiliado", "nombre", "sexo", "fecha_nacimiento"], member_rows)
    write_csv(
        oltp_dir / "inscripcion.csv",
        ["id_inscripcion", "id_afiliado", "id_plan", "id_sede", "fecha_inscripcion"],
        enrollment_rows,
    )
    write_csv(
        oltp_dir / "pago_membresia.csv",
        ["id_pago", "id_inscripcion", "fecha_pago", "concepto", "monto_usd"],
        payments,
    )
    write_csv(
        oltp_dir / "cancelacion.csv",
        ["id_cancelacion", "id_inscripcion", "fecha_cancelacion", "motivo"],
        cancellation_rows,
    )
    write_csv(
        oltp_dir / "acceso.csv",
        ["id_acceso", "id_afiliado", "id_sede", "fecha_acceso", "hora_acceso"],
        check_ins,
    )
    write_csv(
        oltp_dir / "encuesta.csv",
        ["id_encuesta", "id_afiliado", "id_sede", "id_servicio", "fecha_encuesta", "puntaje"],
        surveys,
    )

    generate_excel_files(rng, members, by_member, excel_dir)
    print(
        f"Generated OLTP CSVs ({len(member_rows)} members, {len(enrollment_rows)} enrollments, "
        f"{len(payments)} payments, {len(check_ins)} check-ins, {len(cancellation_rows)} cancellations, "
        f"{len(surveys)} surveys) and 24 Excel files."
    )


if __name__ == "__main__":
    main()
