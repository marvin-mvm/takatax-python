"""Read receipts, invoices, Form 2307s and the COR with Claude vision.

One request per file, run in parallel. Structured outputs guarantee the JSON
shape; the rules engine (not the model) decides what counts.
"""

from __future__ import annotations

import base64
import io
import logging
import os
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Protocol

import anthropic
from PIL import Image, ImageOps, UnidentifiedImageError

from takatax.extract.schema import LLMExtraction, LLMRegistration, to_domain
from takatax.models import DocType, ExtractedDocument, TaxpayerProfile

log = logging.getLogger(__name__)

DEFAULT_MODEL = "claude-sonnet-5-5"
MAX_EDGE_PX = 2000  # enough for 8pt receipt text; keeps image tokens (and cost) bounded


class UnsupportedFile(ValueError):
    pass


@dataclass
class UploadedFile:
    name: str
    data: bytes
    media_type: str = ""


class Extractor(Protocol):
    def extract_documents(self, files: list[UploadedFile], profile: TaxpayerProfile) -> list[ExtractedDocument]: ...

    def read_registration(self, file: UploadedFile) -> LLMRegistration: ...


SYSTEM_PROMPT = """\
You read Philippine tax documents photographed by freelancers and professionals \
and transcribe them into structured data for a BIR quarterly tax computation.

Document types:
- sales_invoice_issued: an invoice or official receipt the TAXPAYER issued to a \
client (the taxpayer's own name/TIN is printed as the seller/issuer). This is income.
- expense_receipt: an invoice, official receipt or cash register receipt from a \
SUPPLIER to the taxpayer. This is a purchase.
- form_2307: BIR Form 2307, Certificate of Creditable Tax Withheld at Source. The \
payor (withholding agent) is the issuer; the payee is the recipient. Use the \
quarter totals: total income payments and total tax withheld. withholding_kind is \
"percentage" when the ATC starts with "PT" or the form shows percentage tax \
withheld; otherwise "income" (ATCs like WI010, WI011, WI157, WC...).
- cor_2303: BIR Certificate of Registration.
- unknown: anything else (screenshots, IDs, blurry non-documents).

Rules:
- Transcribe only what is printed. Never guess a TIN, amount or date; use null.
- TINs as printed, digits and dashes only (e.g. 123-456-789-00000).
- Dates as YYYY-MM-DD. Philippine documents are usually MM/DD/YYYY.
- total_amount is the grand total payable (VAT-inclusive). vat_amount is the VAT \
shown separately, else null.
- expense_category: pick the closest. Meals or entertainment with clients is \
"representation"; groceries, personal food, clothing and household items are \
"personal"; laptops, phones and furniture are "equipment"; inventory or goods \
for resale are "cost_of_sales".
- confidence: 0 to 1, how sure you are that the amounts and TINs are read \
correctly. Use below 0.7 when any key figure is smudged, cut off or ambiguous.
- One file can contain several documents (e.g. two receipts in one photo); \
return each. Return an empty list only if there is no document at all.
- notes: one short sentence on anything unusual (handwritten amounts, \
crossed-out figures, missing BIR permit number), else null.
"""

COR_PROMPT = """\
This should be a BIR Form 2303 Certificate of Registration. Read the TIN, \
registered name, RDO code and every tax type listed. Set vat_registered only if \
VAT (not percentage tax) is listed. Set eight_percent_indicated only if the \
document explicitly mentions the 8% income tax rate option. business_type is \
"goods" for trading/retail/manufacturing lines of business, "services" for \
professions and services, else "unknown". If it is not a COR, set is_cor to false."""


def _prepare(file: UploadedFile) -> dict:
    """Build a content block. Images are re-encoded to bounded-size JPEG."""
    if file.media_type == "application/pdf" or file.name.lower().endswith(".pdf"):
        return {
            "type": "document",
            "source": {"type": "base64", "media_type": "application/pdf",
                       "data": base64.standard_b64encode(file.data).decode()},
        }
    try:
        img = Image.open(io.BytesIO(file.data))
        img = ImageOps.exif_transpose(img)  # phone photos are often stored rotated
    except UnidentifiedImageError as e:
        hint = " iPhone HEIC photos must be converted to JPEG first." if file.name.lower().endswith((".heic", ".heif")) else ""
        raise UnsupportedFile(f"{file.name}: not a readable image or PDF.{hint}") from e
    img = img.convert("RGB")
    img.thumbnail((MAX_EDGE_PX, MAX_EDGE_PX))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return {
        "type": "image",
        "source": {"type": "base64", "media_type": "image/jpeg",
                   "data": base64.standard_b64encode(buf.getvalue()).decode()},
    }


class ClaudeExtractor:
    def __init__(self, client: anthropic.Anthropic | None = None, model: str | None = None,
                 effort: str | None = None, max_workers: int = 8):
        self.client = client or anthropic.Anthropic()
        self.model = model or os.environ.get("TAKATAX_MODEL", DEFAULT_MODEL)
        self.effort = effort or os.environ.get("TAKATAX_EFFORT", "medium")
        self.max_workers = max_workers

    def _parse(self, content: list[dict], output_format, system: str):
        return self.client.beta.messages.parse(
            model=self.model,
            max_tokens=16000,
            # Server-side fallback: if a safety classifier declines, the API retries
            # on Anthropic's recommended fallback model instead of failing the receipt.
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            output_config={"effort": self.effort},
            system=[{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
            messages=[{"role": "user", "content": content}],
            output_format=output_format,
        )

    def _extract_one(self, file: UploadedFile, profile: TaxpayerProfile) -> list[ExtractedDocument]:
        def failed(note: str) -> list[ExtractedDocument]:
            return [ExtractedDocument(source_file=file.name, doc_type=DocType.UNKNOWN, confidence=0.0, notes=note)]

        try:
            block = _prepare(file)
        except UnsupportedFile as e:
            return failed(str(e))

        hint = (f"Taxpayer: {profile.name or 'unknown name'}, TIN {profile.tin}. "
                f"File name: {file.name}. Extract every document in this file.")
        try:
            resp = self._parse([block, {"type": "text", "text": hint}], LLMExtraction, SYSTEM_PROMPT)
        except anthropic.RateLimitError:
            raise  # let the caller back off; the SDK already retried
        except anthropic.APIStatusError as e:
            log.warning("extraction failed for %s: %s (request %s)", file.name, e.message, e.request_id)
            return failed("Could not be read automatically; please enter it manually.")
        except anthropic.APIConnectionError:
            return failed("Network error while reading this file; please retry.")

        if resp.stop_reason == "refusal" or resp.parsed_output is None:
            return failed("Could not be read automatically; please enter it manually.")
        docs = [to_domain(d, file.name) for d in resp.parsed_output.documents]
        return docs or failed("No document found in this file.")

    def extract_documents(self, files: list[UploadedFile], profile: TaxpayerProfile) -> list[ExtractedDocument]:
        with ThreadPoolExecutor(max_workers=self.max_workers) as pool:
            results = pool.map(lambda f: self._extract_one(f, profile), files)
            return [doc for docs in results for doc in docs]

    def read_registration(self, file: UploadedFile) -> LLMRegistration:
        resp = self._parse([_prepare(file), {"type": "text", "text": "Read this certificate."}],
                           LLMRegistration, COR_PROMPT)
        if resp.stop_reason == "refusal" or resp.parsed_output is None:
            raise UnsupportedFile("Could not read the Certificate of Registration.")
        return resp.parsed_output
