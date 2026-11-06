"""Domain models shared by the extraction layer, the rules engine and the API."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, Field


class IncomeTaxRegime(str, Enum):
    """How the taxpayer computes income tax for the year.

    The choice is made once per year (on the COR or the Q1 return) and cannot
    be changed mid-year.
    """

    EIGHT_PERCENT = "8_percent"  # 8% on gross, in lieu of graduated rates AND percentage tax
    GRADUATED_OSD = "graduated_osd"  # graduated rates, 40% optional standard deduction
    GRADUATED_ITEMIZED = "graduated_itemized"  # graduated rates, receipts-based deductions


class BusinessType(str, Enum):
    SERVICES = "services"  # professionals, freelancers, consultants
    GOODS = "goods"  # sellers of goods (has cost of sales)


class TaxpayerProfile(BaseModel):
    tin: str
    name: str = ""
    rdo_code: str | None = None
    regime: IncomeTaxRegime
    business_type: BusinessType = BusinessType.SERVICES
    vat_registered: bool = False
    # Also earns compensation income (employee + side business). Mixed-income
    # earners on 8% do NOT get the 250k reduction on business income.
    mixed_income: bool = False


class DocType(str, Enum):
    SALES_INVOICE_ISSUED = "sales_invoice_issued"  # an invoice/OR the taxpayer issued to a client
    EXPENSE_RECEIPT = "expense_receipt"  # an invoice/OR a supplier issued to the taxpayer
    FORM_2307 = "form_2307"  # certificate of creditable tax withheld at source
    COR_2303 = "cor_2303"  # certificate of registration
    UNKNOWN = "unknown"


class ExpenseCategory(str, Enum):
    COST_OF_SALES = "cost_of_sales"
    RENT = "rent"
    UTILITIES = "utilities"
    COMMUNICATION = "communication"
    SUPPLIES = "supplies"
    TRANSPORTATION = "transportation"
    PROFESSIONAL_FEES = "professional_fees"
    REPRESENTATION = "representation"  # meals/entertainment for clients - capped
    REPAIRS = "repairs"
    TAXES_LICENSES = "taxes_licenses"
    SALARIES = "salaries"
    EQUIPMENT = "equipment"  # capital asset - depreciate, not expense in full
    PERSONAL = "personal"  # groceries, personal meals, etc. - never deductible
    OTHER = "other"


class WithholdingKind(str, Enum):
    INCOME = "income"  # expanded withholding tax (e.g. WI010/WI011 on professional fees)
    PERCENTAGE = "percentage"  # percentage tax withheld (usually by government payors)


class DocStatus(str, Enum):
    ACCEPTED = "accepted"
    NEEDS_REVIEW = "needs_review"  # used in totals, but the user should eyeball it
    REJECTED = "rejected"  # excluded from totals


class ExtractedDocument(BaseModel):
    """One document as read from a photo/PDF, normalized to Decimal money."""

    source_file: str
    doc_type: DocType
    doc_date: date | None = None
    document_number: str | None = None

    issuer_name: str | None = None
    issuer_tin: str | None = None
    recipient_name: str | None = None
    recipient_tin: str | None = None

    total_amount: Decimal = Decimal("0")  # amount on the invoice, VAT-inclusive
    vat_amount: Decimal = Decimal("0")
    expense_category: ExpenseCategory | None = None

    # BIR Form 2307 fields (issuer = payor/withholding agent, recipient = payee)
    period_from: date | None = None
    period_to: date | None = None
    income_payment: Decimal = Decimal("0")
    tax_withheld: Decimal = Decimal("0")
    atc: str | None = None
    withholding_kind: WithholdingKind | None = None

    confidence: float = 1.0  # extractor's self-reported legibility, 0..1
    notes: str | None = None


class ReviewedDocument(BaseModel):
    document: ExtractedDocument
    status: DocStatus
    reasons: list[str] = Field(default_factory=list)


class FormLine(BaseModel):
    """One line of a BIR return, labelled with the wording printed on the form."""

    label: str
    amount: Decimal


class ReturnResult(BaseModel):
    form: str  # "1701Q" / "2551Q"
    year: int
    quarter: int
    required: bool
    due_date: date | None = None
    lines: list[FormLine] = Field(default_factory=list)
    amount_payable: Decimal = Decimal("0")
    warnings: list[str] = Field(default_factory=list)
