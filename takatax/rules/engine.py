"""Quarterly computation: BIR Form 1701Q (income tax) and 2551Q (percentage tax).

Inputs are extracted documents; outputs are the lines of each return, labelled
with the wording on the form, plus warnings. Pure functions, no I/O.

Key rules encoded here:
- 1701Q is CUMULATIVE (Jan 1 to the end of the quarter); there is no Q4 1701Q,
  Q4 goes into the annual 1701/1701A.
- 2551Q is per quarter (not cumulative) and is filed for all four quarters.
- 8% filers pay no percentage tax and get no deductions of any kind; the 250k
  reduction is only for purely self-employed individuals.
- Expense receipts only matter for graduated + itemized deductions.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

from pydantic import BaseModel

from takatax.models import (
    BusinessType,
    DocType,
    ExpenseCategory,
    ExtractedDocument,
    FormLine,
    IncomeTaxRegime,
    ReturnResult,
    ReviewedDocument,
    TaxpayerProfile,
    WithholdingKind,
)
from takatax.rules import rates
from takatax.rules.rates import D, money
from takatax.rules.validation import counted, normalize_tin, review_documents

ZERO = D("0")


class Carryover(BaseModel):
    """Figures from the taxpayer's previously FILED 1701Q(s) for the same year.

    When given, only the current quarter's documents are needed. When omitted,
    the documents must cover Jan 1 to the end of the quarter, and previous
    payments are estimated from them.
    """

    gross: Decimal = ZERO  # cumulative sales/receipts through the previous quarter
    cost_of_sales: Decimal = ZERO
    itemized_deductions: Decimal = ZERO
    tax_paid: Decimal = ZERO  # total paid with previous 1701Qs this year
    cwt_claimed: Decimal = ZERO  # total 2307 credits claimed on previous 1701Qs


@dataclass
class Totals:
    gross: Decimal = ZERO
    cost_of_sales: Decimal = ZERO
    itemized_deductions: Decimal = ZERO
    cwt_income: Decimal = ZERO
    cwt_percentage: Decimal = ZERO
    income_per_2307: Decimal = ZERO
    warnings: list[str] = field(default_factory=list)


def _period_date(doc: ExtractedDocument) -> date | None:
    if doc.doc_type == DocType.FORM_2307:
        return doc.period_to or doc.period_from or doc.doc_date
    return doc.doc_date


def totals(docs: list[ExtractedDocument], profile: TaxpayerProfile) -> Totals:
    t = Totals()
    representation = ZERO
    for doc in docs:
        if doc.doc_type == DocType.SALES_INVOICE_ISSUED:
            amount = doc.total_amount - (doc.vat_amount if profile.vat_registered else ZERO)
            t.gross += amount
        elif doc.doc_type == DocType.EXPENSE_RECEIPT:
            if profile.regime != IncomeTaxRegime.GRADUATED_ITEMIZED:
                continue
            # Input VAT is not an expense for VAT-registered taxpayers.
            amount = doc.total_amount - (doc.vat_amount if profile.vat_registered else ZERO)
            cat = doc.expense_category or ExpenseCategory.OTHER
            if cat == ExpenseCategory.PERSONAL:
                continue
            if cat == ExpenseCategory.COST_OF_SALES and profile.business_type == BusinessType.GOODS:
                t.cost_of_sales += amount
            elif cat == ExpenseCategory.REPRESENTATION:
                representation += amount
            elif cat == ExpenseCategory.EQUIPMENT:
                continue  # capital asset; depreciation schedule not supported yet
            else:
                t.itemized_deductions += amount
        elif doc.doc_type == DocType.FORM_2307:
            if doc.withholding_kind == WithholdingKind.PERCENTAGE:
                t.cwt_percentage += doc.tax_withheld
            else:
                t.cwt_income += doc.tax_withheld
                t.income_per_2307 += doc.income_payment

    if representation:
        if profile.business_type == BusinessType.GOODS:
            cap = rates.RE_CAP_GOODS * (t.gross - t.cost_of_sales)
        else:
            cap = rates.RE_CAP_SERVICES * t.gross
        cap = max(cap, ZERO)
        allowed = min(representation, cap)
        if allowed < representation:
            t.warnings.append(
                f"Representation/entertainment capped at {money(allowed):,} "
                f"of {money(representation):,} claimed (RR 10-2002 limit)."
            )
        t.itemized_deductions += allowed
    return t


def _tax_due(profile: TaxpayerProfile, year: int, gross: Decimal, cos: Decimal, itemized: Decimal):
    """Returns (form lines, tax due) for cumulative figures under the taxpayer's regime."""
    lines = [FormLine(label="Sales/Revenues/Receipts/Fees (cumulative)", amount=money(gross))]
    if profile.regime == IncomeTaxRegime.EIGHT_PERCENT:
        reduction = ZERO if profile.mixed_income else rates.EIGHT_PERCENT_REDUCTION
        taxable = max(gross - reduction, ZERO)
        lines += [
            FormLine(label="Less: Allowable reduction from gross sales/receipts (P250,000)", amount=money(min(reduction, gross))),
            FormLine(label="Taxable income to date", amount=money(taxable)),
        ]
        tax = money(taxable * rates.EIGHT_PERCENT_RATE)
        lines.append(FormLine(label="Tax due (8%)", amount=tax))
        return lines, tax

    gross_income = gross - cos
    if profile.business_type == BusinessType.GOODS:
        lines += [
            FormLine(label="Less: Cost of sales", amount=money(cos)),
            FormLine(label="Gross income", amount=money(gross_income)),
        ]
    if profile.regime == IncomeTaxRegime.GRADUATED_OSD:
        deduction = gross_income * rates.OSD_RATE
        lines.append(FormLine(label="Less: Optional standard deduction (40%)", amount=money(deduction)))
    else:
        deduction = itemized
        lines.append(FormLine(label="Less: Allowable itemized deductions", amount=money(deduction)))
    taxable = gross_income - deduction
    lines.append(FormLine(label="Taxable income/(loss) to date", amount=money(taxable)))
    tax = rates.graduated_income_tax(taxable, year)
    lines.append(FormLine(label="Tax due (graduated rates)", amount=tax))
    return lines, tax


@dataclass
class QuarterRun:
    review: list[ReviewedDocument]
    income_tax: ReturnResult
    percentage_tax: ReturnResult
    sawt: list[dict]


def run_quarter(
    profile: TaxpayerProfile,
    docs: list[ExtractedDocument],
    year: int,
    quarter: int,
    carryover: Carryover | None = None,
) -> QuarterRun:
    q_start, q_end = rates.quarter_bounds(year, quarter)
    window_start = q_start if carryover is not None else date(year, 1, 1)
    review = review_documents(docs, profile, window_start, q_end)
    good = counted(review)

    current = [d for d in good if (_period_date(d) or q_start) >= q_start]
    prior = [d for d in good if (_period_date(d) or q_start) < q_start]

    income_tax = _compute_1701q(profile, good, current, prior, year, quarter, carryover)
    pct_tax = _compute_2551q(profile, current, year, quarter)
    sawt = sawt_rows(profile, current, year, quarter)
    return QuarterRun(review=review, income_tax=income_tax, percentage_tax=pct_tax, sawt=sawt)


def _compute_1701q(profile, good, current, prior, year, quarter, carryover) -> ReturnResult:
    result = ReturnResult(form="1701Q", year=year, quarter=quarter, required=quarter != 4)
    if quarter == 4:
        result.warnings.append(
            "There is no Q4 1701Q. Q4 income goes into the annual return (1701/1701A), due April 15."
        )
        return result
    result.due_date = rates.due_1701q(year, quarter)

    cur = totals(current, profile)
    if carryover is not None:
        gross = carryover.gross + cur.gross
        cos = carryover.cost_of_sales + cur.cost_of_sales
        itemized = carryover.itemized_deductions + cur.itemized_deductions
        prior_paid, prior_cwt = carryover.tax_paid, carryover.cwt_claimed
        result.warnings += cur.warnings
    else:
        ytd = totals(good, profile)
        gross, cos, itemized = ytd.gross, ytd.cost_of_sales, ytd.itemized_deductions
        prior_cwt = totals(prior, profile).cwt_income
        prior_paid = _estimated_prior_payments(profile, prior, year, quarter)
        result.warnings += ytd.warnings
        if quarter > 1:
            result.warnings.append(
                f"Previous-quarter payments estimated at {money(prior_paid):,} from your documents. "
                "Replace with the amounts on your filed 1701Q(s) if they differ."
            )

    lines, tax_due = _tax_due(profile, year, gross, cos, itemized)
    payable = tax_due - prior_paid - prior_cwt - cur.cwt_income
    lines += [
        FormLine(label="Less: Tax payment/s for the previous quarter/s", amount=money(prior_paid)),
        FormLine(label="Less: Creditable tax withheld for the previous quarter/s", amount=money(prior_cwt)),
        FormLine(label="Less: Creditable tax withheld per BIR Form 2307 for this quarter", amount=money(cur.cwt_income)),
        FormLine(label="Tax payable/(overpayment)", amount=money(payable)),
    ]
    result.lines = lines
    result.amount_payable = money(max(payable, ZERO))

    if profile.regime == IncomeTaxRegime.EIGHT_PERCENT:
        if profile.vat_registered:
            result.warnings.append("The 8% option is not available to VAT-registered taxpayers.")
        if gross > rates.VAT_THRESHOLD:
            result.warnings.append(
                "Gross receipts exceeded P3,000,000: the 8% option no longer applies this year and "
                "VAT registration is required. Have a CPA recompute under graduated rates."
            )
    if cur.income_per_2307 > cur.gross:
        result.warnings.append(
            f"Your 2307s this quarter report {money(cur.income_per_2307):,} of income payments but your "
            f"invoices total {money(cur.gross):,}. The BIR cross-matches these; upload the missing invoices."
        )
    if payable < 0:
        result.warnings.append("Overpayment: it carries over to the next quarter / annual return.")
    return result


def _estimated_prior_payments(profile, prior_docs, year, quarter) -> Decimal:
    """Sum of what each earlier 1701Q would have required, computed from the same documents."""
    paid = ZERO
    cwt_so_far = ZERO
    for q in range(1, quarter):
        _, end = rates.quarter_bounds(year, q)
        q_start, _ = rates.quarter_bounds(year, q)
        upto = [d for d in prior_docs if (_period_date(d) or end) <= end]
        t = totals(upto, profile)
        _, due = _tax_due(profile, year, t.gross, t.cost_of_sales, t.itemized_deductions)
        cwt_q = totals([d for d in upto if (_period_date(d) or q_start) >= q_start], profile).cwt_income
        payable = due - paid - cwt_so_far - cwt_q
        paid += max(payable, ZERO)
        cwt_so_far += cwt_q
    return paid


def _compute_2551q(profile, current, year, quarter) -> ReturnResult:
    result = ReturnResult(form="2551Q", year=year, quarter=quarter, required=True)
    if profile.regime == IncomeTaxRegime.EIGHT_PERCENT:
        result.required = False
        result.warnings.append("Not required: the 8% option is in lieu of percentage tax.")
        return result
    if profile.vat_registered:
        result.required = False
        result.warnings.append("VAT-registered taxpayers file 2550Q instead (not supported yet).")
        return result

    result.due_date = rates.due_2551q(year, quarter)
    q_start, _ = rates.quarter_bounds(year, quarter)
    rate = rates.percentage_tax_rate(q_start)
    t = totals(current, profile)
    due = money(t.gross * rate)
    payable = due - t.cwt_percentage
    result.lines = [
        FormLine(label="Taxable amount (gross sales/receipts this quarter)", amount=money(t.gross)),
        FormLine(label=f"Percentage tax due ({rate * 100:.0f}%)", amount=due),
        FormLine(label="Less: Creditable percentage tax withheld per BIR Form 2307", amount=money(t.cwt_percentage)),
        FormLine(label="Tax payable/(overpayment)", amount=money(payable)),
    ]
    result.amount_payable = money(max(payable, ZERO))
    return result


def sawt_rows(profile, current, year, quarter) -> list[dict]:
    """Summary Alphalist of Withholding Taxes rows: the 2307s claimed this quarter."""
    rows = []
    for i, d in enumerate((x for x in current if x.doc_type == DocType.FORM_2307), start=1):
        tin = normalize_tin(d.issuer_tin) or ""
        rows.append(
            {
                "seq": i,
                "payor_tin": tin[:9],
                "payor_branch": tin[9:] or "000",
                "payor_name": d.issuer_name or "",
                "atc": d.atc or "",
                "kind": (d.withholding_kind or WithholdingKind.INCOME).value,
                "income_payment": str(money(d.income_payment)),
                "tax_withheld": str(money(d.tax_withheld)),
            }
        )
    return rows
