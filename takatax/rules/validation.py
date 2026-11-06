"""Sanity checks between extraction and computation.

The model reads documents; this module decides which ones count. Every
document gets a status and human-readable reasons, so the user can see why
a receipt was excluded instead of trusting a black box.
"""

from __future__ import annotations

import re
from datetime import date

from takatax.models import (
    DocStatus,
    DocType,
    ExpenseCategory,
    ExtractedDocument,
    IncomeTaxRegime,
    ReviewedDocument,
    TaxpayerProfile,
)

_TIN_RE = re.compile(r"^\d{9}(\d{3,5})?$")
LOW_CONFIDENCE = 0.7


def normalize_tin(tin: str | None) -> str | None:
    """'123-456-789-000' -> '123456789000'. Returns None if it isn't a TIN."""
    if not tin:
        return None
    digits = re.sub(r"[\s\-]", "", tin)
    return digits if _TIN_RE.match(digits) else None


def same_taxpayer(a: str | None, b: str | None) -> bool:
    """Compare on the 9-digit TIN; branch codes are often omitted on documents."""
    na, nb = normalize_tin(a), normalize_tin(b)
    return bool(na and nb and na[:9] == nb[:9])


def _date_for_period(doc: ExtractedDocument) -> date | None:
    if doc.doc_type == DocType.FORM_2307:
        return doc.period_to or doc.period_from or doc.doc_date
    return doc.doc_date


def review_documents(
    docs: list[ExtractedDocument],
    profile: TaxpayerProfile,
    period_start: date,
    period_end: date,
) -> list[ReviewedDocument]:
    """Classify each document as accepted / needs_review / rejected for a period."""
    reviewed: list[ReviewedDocument] = []
    seen: set[tuple[str, str, str]] = set()

    for doc in docs:
        reasons: list[str] = []
        status = DocStatus.ACCEPTED

        def reject(msg: str) -> None:
            nonlocal status
            reasons.append(msg)
            status = DocStatus.REJECTED

        def flag(msg: str) -> None:
            nonlocal status
            reasons.append(msg)
            if status == DocStatus.ACCEPTED:
                status = DocStatus.NEEDS_REVIEW

        if doc.doc_type in (DocType.UNKNOWN, DocType.COR_2303):
            reject("Not an invoice, receipt or Form 2307.")
            reviewed.append(ReviewedDocument(document=doc, status=status, reasons=reasons))
            continue

        d = _date_for_period(doc)
        if d is None:
            flag("No date found; cannot confirm it belongs to this period.")
        elif not (period_start <= d <= period_end):
            reject(f"Dated {d.isoformat()}, outside {period_start.isoformat()} to {period_end.isoformat()}.")

        if doc.confidence < LOW_CONFIDENCE:
            flag("Photo was hard to read; please double-check the amounts.")

        key_number = (doc.document_number or "").strip().upper()
        key_tin = (normalize_tin(doc.issuer_tin) or "")[:9]
        if key_number and key_tin:
            key = (doc.doc_type.value, key_tin, key_number)
            if key in seen:
                reject("Duplicate of another uploaded document (same issuer TIN and number).")
            seen.add(key)

        if doc.doc_type == DocType.FORM_2307:
            if not same_taxpayer(doc.recipient_tin, profile.tin):
                reject("Payee TIN on this 2307 does not match your TIN; you cannot claim it.")
            if doc.tax_withheld <= 0:
                reject("No tax withheld on this 2307.")
            if not normalize_tin(doc.issuer_tin):
                flag("Payor TIN is missing or unreadable; it is required for the SAWT.")

        elif doc.doc_type == DocType.SALES_INVOICE_ISSUED:
            if doc.issuer_tin and not same_taxpayer(doc.issuer_tin, profile.tin):
                flag("This invoice was not issued under your TIN. Is it actually an expense?")
            if doc.total_amount <= 0:
                reject("No amount found.")

        elif doc.doc_type == DocType.EXPENSE_RECEIPT:
            if profile.regime != IncomeTaxRegime.GRADUATED_ITEMIZED:
                reject(
                    "Expense receipts do not change your tax under the "
                    + ("8% option." if profile.regime == IncomeTaxRegime.EIGHT_PERCENT else "40% OSD.")
                )
            else:
                if doc.total_amount <= 0:
                    reject("No amount found.")
                if not normalize_tin(doc.issuer_tin):
                    reject("Seller TIN missing; a deduction needs a valid invoice/receipt.")
                if doc.expense_category == ExpenseCategory.PERSONAL:
                    reject("Personal or living expenses are not deductible.")
                if doc.recipient_tin and not same_taxpayer(doc.recipient_tin, profile.tin):
                    flag("Receipt is addressed to a different TIN.")
                elif not doc.recipient_tin:
                    flag("Receipt is not addressed to your name/TIN; the BIR may disallow it.")
                if doc.expense_category == ExpenseCategory.EQUIPMENT:
                    flag("Equipment is a capital asset; only depreciation is deductible each year.")

        reviewed.append(ReviewedDocument(document=doc, status=status, reasons=reasons))
    return reviewed


def counted(reviewed: list[ReviewedDocument]) -> list[ExtractedDocument]:
    return [r.document for r in reviewed if r.status != DocStatus.REJECTED]
