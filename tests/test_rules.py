from datetime import date
from decimal import Decimal as D

import pytest

from takatax.models import (
    BusinessType,
    DocStatus,
    DocType,
    ExpenseCategory,
    ExtractedDocument,
    IncomeTaxRegime,
    TaxpayerProfile,
    WithholdingKind,
)
from takatax.rules import rates
from takatax.rules.engine import Carryover, run_quarter
from takatax.rules.optimizer import compare_regimes

ME = "123-456-789-000"
CLIENT = "987-654-321-000"


def profile(regime, **kw):
    return TaxpayerProfile(tin=ME, name="Dra. Santos", regime=regime, **kw)


def invoice(amount, on, number):
    return ExtractedDocument(
        source_file=f"inv{number}.jpg", doc_type=DocType.SALES_INVOICE_ISSUED,
        doc_date=on, document_number=str(number), issuer_tin=ME, total_amount=D(amount),
    )


def f2307(income, withheld, period_to, kind=WithholdingKind.INCOME, payee=ME, number="1"):
    return ExtractedDocument(
        source_file=f"2307-{number}.jpg", doc_type=DocType.FORM_2307, document_number=number,
        issuer_name="Client Corp", issuer_tin=CLIENT, recipient_tin=payee,
        period_from=date(period_to.year, period_to.month, 1), period_to=period_to,
        income_payment=D(income), tax_withheld=D(withheld), atc="WI011", withholding_kind=kind,
    )


def expense(amount, on, number, cat=ExpenseCategory.SUPPLIES, recipient=ME, seller="111222333000"):
    return ExtractedDocument(
        source_file=f"exp{number}.jpg", doc_type=DocType.EXPENSE_RECEIPT, doc_date=on,
        document_number=str(number), issuer_tin=seller, recipient_tin=recipient,
        total_amount=D(amount), expense_category=cat,
    )


def line(result, prefix):
    return next(l.amount for l in result.lines if l.label.startswith(prefix))


# --- rates -----------------------------------------------------------------

@pytest.mark.parametrize(
    "taxable,year,expected",
    [
        ("250000", 2024, "0"),
        ("400000", 2024, "22500"),
        ("800000", 2024, "102500"),
        ("1000000", 2024, "152500"),
        ("400000", 2022, "30000"),
        ("-5000", 2024, "0"),
    ],
)
def test_graduated_table(taxable, year, expected):
    assert rates.graduated_income_tax(D(taxable), year) == D(expected)


def test_percentage_tax_rate_create_window():
    assert rates.percentage_tax_rate(date(2023, 4, 1)) == D("0.01")
    assert rates.percentage_tax_rate(date(2023, 7, 1)) == D("0.03")


def test_deadlines():
    assert rates.due_1701q(2026, 3) == date(2026, 11, 15)
    assert rates.due_2551q(2026, 3) == date(2026, 10, 25)
    assert rates.due_2551q(2026, 4) == date(2027, 1, 25)


# --- 8% ----------------------------------------------------------------------

def test_eight_percent_q1_with_250k_reduction_and_cwt():
    docs = [invoice("300000", date(2026, 2, 10), 1), invoice("100000", date(2026, 3, 5), 2),
            f2307("200000", "10000", date(2026, 3, 31))]
    run = run_quarter(profile(IncomeTaxRegime.EIGHT_PERCENT), docs, 2026, 1)
    it = run.income_tax
    assert line(it, "Taxable income to date") == D("150000.00")
    assert line(it, "Tax due (8%)") == D("12000.00")
    assert it.amount_payable == D("2000.00")
    assert run.percentage_tax.required is False


def test_eight_percent_mixed_income_has_no_reduction():
    docs = [invoice("100000", date(2026, 1, 15), 1)]
    run = run_quarter(profile(IncomeTaxRegime.EIGHT_PERCENT, mixed_income=True), docs, 2026, 1)
    assert run.income_tax.amount_payable == D("8000.00")


def test_eight_percent_expense_receipts_are_rejected_not_counted():
    docs = [invoice("500000", date(2026, 1, 15), 1), expense("50000", date(2026, 1, 20), 9)]
    run = run_quarter(profile(IncomeTaxRegime.EIGHT_PERCENT), docs, 2026, 1)
    statuses = {r.document.source_file: r.status for r in run.review}
    assert statuses["exp9.jpg"] == DocStatus.REJECTED
    assert run.income_tax.amount_payable == D("20000.00")


def test_cumulative_q2_estimates_prior_payment():
    docs = [invoice("400000", date(2026, 2, 1), 1), invoice("200000", date(2026, 5, 1), 2)]
    run = run_quarter(profile(IncomeTaxRegime.EIGHT_PERCENT), docs, 2026, 2)
    it = run.income_tax
    # YTD taxable 350k * 8% = 28k; Q1 would have paid (400k-250k)*8% = 12k.
    assert line(it, "Tax due (8%)") == D("28000.00")
    assert line(it, "Less: Tax payment/s for the previous") == D("12000.00")
    assert it.amount_payable == D("16000.00")


def test_carryover_mode_only_needs_current_quarter_docs():
    docs = [invoice("200000", date(2026, 5, 1), 2), invoice("999999", date(2026, 2, 1), 1)]
    co = Carryover(gross=D("400000"), tax_paid=D("12000"))
    run = run_quarter(profile(IncomeTaxRegime.EIGHT_PERCENT), docs, 2026, 2, carryover=co)
    assert run.income_tax.amount_payable == D("16000.00")
    rejected = [r for r in run.review if r.status == DocStatus.REJECTED]
    assert [r.document.source_file for r in rejected] == ["inv1.jpg"]


def test_no_q4_1701q():
    run = run_quarter(profile(IncomeTaxRegime.EIGHT_PERCENT), [], 2026, 4)
    assert run.income_tax.required is False


def test_eight_percent_over_3m_warns():
    docs = [invoice("3100000", date(2026, 3, 1), 1)]
    run = run_quarter(profile(IncomeTaxRegime.EIGHT_PERCENT), docs, 2026, 1)
    assert any("3,000,000" in w for w in run.income_tax.warnings)


# --- graduated ------------------------------------------------------------------

def test_osd_and_percentage_tax():
    docs = [invoice("600000", date(2026, 8, 1), 1),
            f2307("100000", "1000", date(2026, 9, 30), kind=WithholdingKind.PERCENTAGE, number="7")]
    run = run_quarter(profile(IncomeTaxRegime.GRADUATED_OSD), docs, 2026, 3)
    # taxable = 600k * 60% = 360k -> 15% of 110k = 16,500
    assert run.income_tax.amount_payable == D("16500.00")
    pt = run.percentage_tax
    assert line(pt, "Percentage tax due") == D("18000.00")
    assert pt.amount_payable == D("17000.00")


def test_itemized_caps_representation_and_drops_personal():
    docs = [
        invoice("1000000", date(2026, 1, 10), 1),
        expense("100000", date(2026, 1, 11), 2, ExpenseCategory.RENT),
        expense("50000", date(2026, 1, 12), 3, ExpenseCategory.REPRESENTATION),
        expense("8000", date(2026, 1, 13), 4, ExpenseCategory.PERSONAL),
    ]
    run = run_quarter(profile(IncomeTaxRegime.GRADUATED_ITEMIZED), docs, 2026, 1)
    # deductions = 100k rent + min(50k, 1% of 1M) = 110k
    assert line(run.income_tax, "Less: Allowable itemized") == D("110000.00")
    assert any("capped" in w for w in run.income_tax.warnings)


def test_goods_seller_osd_on_gross_income():
    docs = [invoice("1000000", date(2026, 1, 10), 1),
            expense("600000", date(2026, 1, 11), 2, ExpenseCategory.COST_OF_SALES)]
    p = profile(IncomeTaxRegime.GRADUATED_ITEMIZED, business_type=BusinessType.GOODS)
    run = run_quarter(p, docs, 2026, 1)
    assert line(run.income_tax, "Gross income") == D("400000.00")


# --- validation -----------------------------------------------------------------

def test_2307_for_someone_else_is_rejected():
    docs = [invoice("300000", date(2026, 1, 10), 1),
            f2307("100000", "5000", date(2026, 3, 31), payee="555666777000")]
    run = run_quarter(profile(IncomeTaxRegime.EIGHT_PERCENT), docs, 2026, 1)
    assert line(run.income_tax, "Less: Creditable tax withheld per") == D("0.00")
    assert run.sawt == []


def test_duplicates_and_out_of_period_are_rejected():
    docs = [invoice("100000", date(2026, 1, 10), 1), invoice("100000", date(2026, 1, 10), 1),
            invoice("100000", date(2025, 12, 31), 3)]
    p = profile(IncomeTaxRegime.EIGHT_PERCENT)
    run = run_quarter(p, docs, 2026, 1)
    assert [r.status for r in run.review] == [DocStatus.ACCEPTED, DocStatus.REJECTED, DocStatus.REJECTED]


def test_2307_without_invoices_warns():
    docs = [f2307("100000", "5000", date(2026, 3, 31))]
    run = run_quarter(profile(IncomeTaxRegime.EIGHT_PERCENT), docs, 2026, 1)
    assert any("cross-matches" in w for w in run.income_tax.warnings)


def test_sawt_rows():
    docs = [invoice("100000", date(2026, 1, 10), 1), f2307("100000", "5000", date(2026, 3, 31))]
    run = run_quarter(profile(IncomeTaxRegime.EIGHT_PERCENT), docs, 2026, 1)
    assert run.sawt == [{
        "seq": 1, "payor_tin": "987654321", "payor_branch": "000", "payor_name": "Client Corp",
        "atc": "WI011", "kind": "income", "income_payment": "100000.00", "tax_withheld": "5000.00",
    }]


# --- optimizer ------------------------------------------------------------------

def test_compare_regimes_typical_freelancer_prefers_8_percent():
    options = compare_regimes(2026, D("1200000"))
    assert options[0].regime == IncomeTaxRegime.EIGHT_PERCENT
    assert options[0].total == D("76000.00")  # (1.2M - 250k) * 8%


def test_compare_regimes_high_expense_business_prefers_itemized():
    options = compare_regimes(2026, D("2500000"), annual_expenses=D("2000000"))
    assert options[0].regime == IncomeTaxRegime.GRADUATED_ITEMIZED


def test_compare_regimes_mixed_income_is_marginal():
    options = compare_regimes(2026, D("500000"), compensation_income=D("600000"))
    by = {o.regime: o for o in options}
    assert by[IncomeTaxRegime.EIGHT_PERCENT].income_tax == D("40000.00")
    # 300k taxable on top of 600k salary: tax(900k) - tax(600k) = 127,500 - 62,500
    assert by[IncomeTaxRegime.GRADUATED_OSD].income_tax == D("65000.00")
