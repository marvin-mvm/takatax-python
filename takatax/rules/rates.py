"""Statutory rates and deadlines (NIRC as amended by TRAIN, CREATE and EOPT).

Every number here is a legal parameter. Keep them in one place, cite the
source, and add a dated entry instead of editing an old one when the law
changes, so past quarters keep computing correctly.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal

D = Decimal
CENT = D("0.01")


def money(x: Decimal) -> Decimal:
    return x.quantize(CENT, rounding=ROUND_HALF_UP)


# --- Income tax: graduated rates for individuals (NIRC Sec. 24(A)(2)(a)) ---
# (lower bound, base tax at lower bound, rate on excess over lower bound)
_GRADUATED_2018_2022 = [
    (D("0"), D("0"), D("0")),
    (D("250000"), D("0"), D("0.20")),
    (D("400000"), D("30000"), D("0.25")),
    (D("800000"), D("130000"), D("0.30")),
    (D("2000000"), D("490000"), D("0.32")),
    (D("8000000"), D("2410000"), D("0.35")),
]
_GRADUATED_2023_ONWARD = [
    (D("0"), D("0"), D("0")),
    (D("250000"), D("0"), D("0.15")),
    (D("400000"), D("22500"), D("0.20")),
    (D("800000"), D("102500"), D("0.25")),
    (D("2000000"), D("402500"), D("0.30")),
    (D("8000000"), D("2202500"), D("0.35")),
]


def graduated_income_tax(taxable_income: Decimal, year: int) -> Decimal:
    if year < 2018:
        raise ValueError("Pre-TRAIN years are not supported")
    table = _GRADUATED_2023_ONWARD if year >= 2023 else _GRADUATED_2018_2022
    if taxable_income <= 0:
        return D("0")
    for lower, base, rate in reversed(table):
        if taxable_income > lower:
            return money(base + (taxable_income - lower) * rate)
    return D("0")


# --- 8% income tax option (NIRC Sec. 24(A)(2)(b)) ---
EIGHT_PERCENT_RATE = D("0.08")
EIGHT_PERCENT_REDUCTION = D("250000")  # not available to mixed-income earners
VAT_THRESHOLD = D("3000000")  # 8% option and percentage tax only up to this gross

# --- Optional standard deduction (NIRC Sec. 34(L)) ---
OSD_RATE = D("0.40")

# --- Representation & entertainment cap (RR 10-2002) ---
RE_CAP_SERVICES = D("0.01")  # of net revenue
RE_CAP_GOODS = D("0.005")  # of net sales


# --- Percentage tax on non-VAT persons (NIRC Sec. 116) ---
def percentage_tax_rate(on: date) -> Decimal:
    # CREATE Act cut the rate to 1% from 1 Jul 2020 to 30 Jun 2023.
    if date(2020, 7, 1) <= on <= date(2023, 6, 30):
        return D("0.01")
    return D("0.03")


# --- Periods and deadlines ---
def quarter_bounds(year: int, quarter: int) -> tuple[date, date]:
    if quarter not in (1, 2, 3, 4):
        raise ValueError("quarter must be 1-4")
    start = date(year, 3 * quarter - 2, 1)
    end = date(year + 1, 1, 1) if quarter == 4 else date(year, 3 * quarter + 1, 1)
    return start, end - timedelta(days=1)


def due_1701q(year: int, quarter: int) -> date:
    # Q1: May 15, Q2: Aug 15, Q3: Nov 15. There is no Q4 1701Q.
    return {1: date(year, 5, 15), 2: date(year, 8, 15), 3: date(year, 11, 15)}[quarter]


def due_2551q(year: int, quarter: int) -> date:
    # 25 days after the close of the quarter.
    _, end = quarter_bounds(year, quarter)
    return end + timedelta(days=25)
