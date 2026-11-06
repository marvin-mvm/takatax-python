"""Annual regime comparison: 8% vs graduated+OSD vs graduated+itemized.

This is the free calculator / lead magnet. The regime is locked for the whole
year once chosen (on registration or the Q1 return), so the decision has to
be made before May 15 -- a natural seasonal marketing moment.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from pydantic import BaseModel

from takatax.models import BusinessType, IncomeTaxRegime
from takatax.rules import rates
from takatax.rules.rates import D, money

ZERO = D("0")


class RegimeOption(BaseModel):
    regime: IncomeTaxRegime
    eligible: bool
    income_tax: Decimal  # tax attributable to the business income
    percentage_tax: Decimal
    total: Decimal
    note: str = ""


def compare_regimes(
    year: int,
    annual_gross: Decimal,
    annual_expenses: Decimal = ZERO,
    cost_of_sales: Decimal = ZERO,
    business_type: BusinessType = BusinessType.SERVICES,
    compensation_income: Decimal = ZERO,
) -> list[RegimeOption]:
    """Cheapest eligible option first. Assumes a non-VAT taxpayer.

    For mixed-income earners (compensation_income > 0) the graduated options
    are computed at the margin: tax on (salary + business) minus tax on salary
    alone, because the salary already uses up the lower brackets.
    """
    mixed = compensation_income > 0
    pt = money(annual_gross * rates.percentage_tax_rate(date(year, 12, 31)))
    gross_income = annual_gross - (cost_of_sales if business_type == BusinessType.GOODS else ZERO)

    def graduated_on_top(business_taxable: Decimal) -> Decimal:
        base = rates.graduated_income_tax(compensation_income, year)
        return rates.graduated_income_tax(compensation_income + business_taxable, year) - base

    reduction = ZERO if mixed else rates.EIGHT_PERCENT_REDUCTION
    eight = money(max(annual_gross - reduction, ZERO) * rates.EIGHT_PERCENT_RATE)
    osd_tax = graduated_on_top(gross_income * (1 - rates.OSD_RATE))
    itemized_tax = graduated_on_top(max(gross_income - annual_expenses, ZERO))

    eligible_8 = annual_gross <= rates.VAT_THRESHOLD
    eight_note = "No deductions, no percentage tax, simplest bookkeeping."
    if mixed:
        eight_note = "Mixed-income earners get no P250,000 reduction under 8%."
    if not eligible_8:
        eight_note = "Gross above P3M: not eligible, VAT applies."

    options = [
        RegimeOption(
            regime=IncomeTaxRegime.EIGHT_PERCENT, eligible=eligible_8, income_tax=eight,
            percentage_tax=ZERO, total=eight, note=eight_note,
        ),
        RegimeOption(
            regime=IncomeTaxRegime.GRADUATED_OSD, eligible=True, income_tax=osd_tax,
            percentage_tax=pt, total=osd_tax + pt,
            note="No receipts needed: 40% of gross income is deducted automatically.",
        ),
        RegimeOption(
            regime=IncomeTaxRegime.GRADUATED_ITEMIZED, eligible=True, income_tax=itemized_tax,
            percentage_tax=pt, total=itemized_tax + pt,
            note="Needs valid invoices/receipts in your name for every peso claimed.",
        ),
    ]
    return sorted(options, key=lambda o: (not o.eligible, o.total))
