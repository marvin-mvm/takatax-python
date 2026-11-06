"""The JSON shape Claude must return for each uploaded file.

Kept deliberately flat (strings, floats, enums) so structured outputs can
enforce it; conversion to Decimal/date happens in `to_domain`.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Literal

from pydantic import BaseModel

from takatax.models import (
    DocType,
    ExpenseCategory,
    ExtractedDocument,
    IncomeTaxRegime,
    WithholdingKind,
)


class LLMDocument(BaseModel):
    doc_type: DocType
    doc_date: str | None  # YYYY-MM-DD
    document_number: str | None
    issuer_name: str | None
    issuer_tin: str | None
    recipient_name: str | None
    recipient_tin: str | None
    total_amount: float | None
    vat_amount: float | None
    expense_category: ExpenseCategory | None
    period_from: str | None
    period_to: str | None
    income_payment: float | None
    tax_withheld: float | None
    atc: str | None
    withholding_kind: WithholdingKind | None
    confidence: float
    notes: str | None


class LLMExtraction(BaseModel):
    documents: list[LLMDocument]


class LLMRegistration(BaseModel):
    """What we can read off a BIR Form 2303 (Certificate of Registration)."""

    is_cor: bool
    tin: str | None
    registered_name: str | None
    rdo_code: str | None
    tax_types: list[str]  # as printed, e.g. "Income Tax", "Percentage Tax - Quarterly"
    vat_registered: bool
    eight_percent_indicated: bool  # only if the COR explicitly says 8% / "in lieu of"
    business_type: Literal["services", "goods", "unknown"]


def _date(s: str | None) -> date | None:
    if not s:
        return None
    try:
        return date.fromisoformat(s[:10])
    except ValueError:
        return None


def _money(x: float | None) -> Decimal:
    if x is None:
        return Decimal("0")
    try:
        return Decimal(str(x)).quantize(Decimal("0.01"))
    except InvalidOperation:
        return Decimal("0")


def to_domain(doc: LLMDocument, source_file: str) -> ExtractedDocument:
    return ExtractedDocument(
        source_file=source_file,
        doc_type=doc.doc_type,
        doc_date=_date(doc.doc_date),
        document_number=doc.document_number,
        issuer_name=doc.issuer_name,
        issuer_tin=doc.issuer_tin,
        recipient_name=doc.recipient_name,
        recipient_tin=doc.recipient_tin,
        total_amount=_money(doc.total_amount),
        vat_amount=_money(doc.vat_amount),
        expense_category=doc.expense_category,
        period_from=_date(doc.period_from),
        period_to=_date(doc.period_to),
        income_payment=_money(doc.income_payment),
        tax_withheld=_money(doc.tax_withheld),
        atc=doc.atc,
        withholding_kind=doc.withholding_kind,
        confidence=max(0.0, min(1.0, doc.confidence)),
        notes=doc.notes,
    )


def suggested_regime(reg: LLMRegistration) -> IncomeTaxRegime | None:
    """Only trust the COR for 8%; OSD vs itemized is elected on the return, not the COR."""
    if reg.eight_percent_indicated and not reg.vat_registered:
        return IncomeTaxRegime.EIGHT_PERCENT
    return None
