"""Demo extractor: returns a realistic sample shoebox instead of reading the files.

Enabled with TAKATAX_DEMO=1 so the full flow can be previewed without an
Anthropic API key. Uploaded files are ignored (only counted).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal as D

from takatax.extract.claude import UploadedFile
from takatax.extract.schema import LLMRegistration
from takatax.models import (
    DocType,
    ExpenseCategory,
    ExtractedDocument,
    TaxpayerProfile,
    WithholdingKind,
)

DEMO_TIN = "123-456-789-000"
CLIENTS = [
    ("Bayanihan Digital Inc.", "201-555-301-000"),
    ("Mabuhay Realty Corp.", "202-555-302-000"),
    ("Kalayaan Health Partners", "203-555-303-000"),
]


class DemoExtractor:
    def __init__(self, year: int | None = None):
        self.year = year or date.today().year

    def read_registration(self, file: UploadedFile) -> LLMRegistration:
        return LLMRegistration(
            is_cor=True, tin=DEMO_TIN, registered_name="Maria Santos (demo)", rdo_code="050",
            tax_types=["Income Tax"], vat_registered=False, eight_percent_indicated=True,
            business_type="services",
        )

    def extract_documents(self, files: list[UploadedFile], profile: TaxpayerProfile) -> list[ExtractedDocument]:
        y, me = self.year, profile.tin
        docs: list[ExtractedDocument] = []

        def name(i: int) -> str:
            return files[i % len(files)].name if files else f"sample-{i}.jpg"

        # One invoice per client per month, Jan-Sep.
        n = 0
        for month in range(1, 10):
            for c, (client, _) in enumerate(CLIENTS):
                amount = D(("45000", "38000", "52000")[c])
                docs.append(ExtractedDocument(
                    source_file=name(n), doc_type=DocType.SALES_INVOICE_ISSUED,
                    doc_date=date(y, month, 5 + c * 7), document_number=f"SI-{month:02d}{c + 1:02d}",
                    issuer_name=profile.name or "You", issuer_tin=me, recipient_name=client,
                    total_amount=amount, confidence=0.96,
                ))
                n += 1

        # Quarterly 2307s from the two corporate clients (5% EWT on professional fees).
        for q in (1, 2, 3):
            for c, (client, tin) in enumerate(CLIENTS[:2]):
                income = D(("135000", "114000")[c])
                docs.append(ExtractedDocument(
                    source_file=name(n), doc_type=DocType.FORM_2307, document_number=f"2307-Q{q}-{c + 1}",
                    issuer_name=client, issuer_tin=tin, recipient_tin=me,
                    period_from=date(y, 3 * q - 2, 1), period_to=date(y, 3 * q, {1: 31, 2: 30, 3: 30}[q]),
                    income_payment=income, tax_withheld=income * D("0.05"), atc="WI011",
                    withholding_kind=WithholdingKind.INCOME, confidence=0.93,
                ))
                n += 1

        # The usual shoebox noise.
        docs += [
            ExtractedDocument(
                source_file=name(n), doc_type=DocType.EXPENSE_RECEIPT, doc_date=date(y, 8, 14),
                document_number="OR-88121", issuer_name="Kape't Kwentuhan Cafe", issuer_tin="301-555-401-000",
                recipient_tin=me, total_amount=D("2450"), expense_category=ExpenseCategory.REPRESENTATION,
                confidence=0.9,
            ),
            ExtractedDocument(
                source_file=name(n + 1), doc_type=DocType.EXPENSE_RECEIPT, doc_date=date(y, 9, 2),
                document_number="CR-55102", issuer_name="SM Supermarket", issuer_tin="302-555-402-000",
                total_amount=D("6320"), expense_category=ExpenseCategory.PERSONAL, confidence=0.88,
            ),
            ExtractedDocument(
                source_file=name(n + 2), doc_type=DocType.SALES_INVOICE_ISSUED, doc_date=date(y, 9, 26),
                document_number="SI-0901", issuer_tin=me, recipient_name=CLIENTS[0][0],
                total_amount=D("45000"), confidence=0.95, notes="Second photo of the same invoice.",
            ),
            ExtractedDocument(
                source_file=name(n + 3), doc_type=DocType.SALES_INVOICE_ISSUED, doc_date=date(y, 9, 29),
                document_number="SI-0904", issuer_tin=me, recipient_name="Walk-in client",
                total_amount=D("8500"), confidence=0.55, notes="Amount is handwritten and smudged.",
            ),
        ]
        return docs
