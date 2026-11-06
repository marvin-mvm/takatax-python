"""HTTP API: upload -> extract -> paywall summary -> pay -> results.

MVP storage is in-memory and raw images are never kept: they are read,
sent for extraction and dropped. Swap `RUNS` for Postgres and `DevPayments`
for a PayMongo/Xendit GCash checkout before launch (see docs/STRATEGY.md).
"""

from __future__ import annotations

import csv
import io
import os
import uuid
import zipfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, PlainTextResponse
from starlette.concurrency import run_in_threadpool

from takatax.extract.claude import ClaudeExtractor, Extractor, UploadedFile
from takatax.extract.demo import DemoExtractor
from takatax.extract.schema import suggested_regime
from takatax.models import BusinessType, DocStatus, DocType, IncomeTaxRegime, TaxpayerProfile
from takatax.rules.engine import Carryover, QuarterRun, run_quarter
from takatax.rules.optimizer import compare_regimes

PRICE_PHP = int(os.environ.get("TAKATAX_PRICE_PHP", "199"))
MAX_FILES = 300
MAX_TOTAL_BYTES = 250 * 1024 * 1024
ALLOWED_EXT = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".pdf", ".heic", ".heif")


@dataclass
class Run:
    id: str
    profile: TaxpayerProfile
    year: int
    quarter: int
    result: QuarterRun
    created_at: datetime
    paid: bool = False
    files: list[str] = field(default_factory=list)


RUNS: dict[str, Run] = {}

app = FastAPI(title="Takatax", version="0.1.0")


def demo_mode() -> bool:
    return os.environ.get("TAKATAX_DEMO") == "1"


def get_extractor(request: Request, year: int) -> Extractor:
    ex = getattr(request.app.state, "extractor", None)
    if ex is not None:
        return ex
    if demo_mode():
        return DemoExtractor(year)
    ex = request.app.state.extractor = ClaudeExtractor()
    return ex


def _unpack(uploads: list[tuple[str, bytes]]) -> list[UploadedFile]:
    """Flatten ZIPs, skip junk, enforce limits (zip-bomb safe: checks declared sizes)."""
    out: list[UploadedFile] = []
    total = 0

    def add(name: str, data: bytes) -> None:
        nonlocal total
        base = name.rsplit("/", 1)[-1]
        if base.startswith(".") or "__MACOSX" in name or not base.lower().endswith(ALLOWED_EXT):
            return
        total += len(data)
        if len(out) >= MAX_FILES or total > MAX_TOTAL_BYTES:
            raise HTTPException(413, f"Too many or too large files (max {MAX_FILES} files).")
        out.append(UploadedFile(name=name, data=data))

    for name, data in uploads:
        if name.lower().endswith(".zip"):
            try:
                zf = zipfile.ZipFile(io.BytesIO(data))
            except zipfile.BadZipFile:
                raise HTTPException(400, f"{name} is not a valid ZIP file.")
            if sum(i.file_size for i in zf.infolist()) > MAX_TOTAL_BYTES:
                raise HTTPException(413, "ZIP contents are too large.")
            for info in zf.infolist():
                if not info.is_dir():
                    add(info.filename, zf.read(info))
        else:
            add(name, data)
    return out


@app.post("/runs")
async def create_run(
    request: Request,
    year: int = Form(...),
    quarter: int = Form(..., ge=1, le=4),
    files: list[UploadFile] = File(...),
    cor: UploadFile | None = File(None),
    tin: str | None = Form(None),
    name: str | None = Form(None),
    regime: IncomeTaxRegime | None = Form(None),
    business_type: BusinessType | None = Form(None),
    vat_registered: bool | None = Form(None),
    mixed_income: bool = Form(False),
    carryover_gross: Decimal | None = Form(None),
    carryover_tax_paid: Decimal | None = Form(None),
    carryover_cwt_claimed: Decimal | None = Form(None),
    carryover_cost_of_sales: Decimal | None = Form(None),
    carryover_itemized_deductions: Decimal | None = Form(None),
):
    extractor = get_extractor(request, year)

    # 1. Anchor: the COR fills in what the user didn't type. Explicit fields win.
    reg = None
    if cor is not None and cor.filename:
        cor_file = UploadedFile(name=cor.filename, data=await cor.read())
        reg = await run_in_threadpool(extractor.read_registration, cor_file)
        if not reg.is_cor:
            raise HTTPException(422, "The first file doesn't look like a BIR Form 2303 (COR).")
    tin = tin or (reg.tin if reg else None)
    regime = regime or (suggested_regime(reg) if reg else None)
    if not tin:
        raise HTTPException(422, "We need your TIN (type it, or upload your COR).")
    if regime is None:
        raise HTTPException(
            422,
            "Which income tax option did you choose this year: 8_percent, graduated_osd or "
            "graduated_itemized? (It's on your Q1 1701Q or your COR.)",
        )
    if business_type is None:
        business_type = BusinessType.GOODS if (reg and reg.business_type == "goods") else BusinessType.SERVICES
    profile = TaxpayerProfile(
        tin=tin,
        name=name or (reg.registered_name if reg and reg.registered_name else ""),
        rdo_code=reg.rdo_code if reg else None,
        regime=regime,
        business_type=business_type,
        vat_registered=vat_registered if vat_registered is not None else bool(reg and reg.vat_registered),
        mixed_income=mixed_income,
    )

    # 2. Shoebox dump.
    uploads = [(f.filename or "upload", await f.read()) for f in files]
    unpacked = _unpack(uploads)
    if not unpacked:
        raise HTTPException(400, "No images or PDFs found in the upload.")
    docs = await run_in_threadpool(extractor.extract_documents, unpacked, profile)

    # 3. Rules engine.
    carry_fields = {
        "gross": carryover_gross, "tax_paid": carryover_tax_paid, "cwt_claimed": carryover_cwt_claimed,
        "cost_of_sales": carryover_cost_of_sales, "itemized_deductions": carryover_itemized_deductions,
    }
    carryover = None
    if any(v is not None for v in carry_fields.values()):
        carryover = Carryover(**{k: v for k, v in carry_fields.items() if v is not None})
    result = run_quarter(profile, docs, year, quarter, carryover)

    run = Run(id=uuid.uuid4().hex, profile=profile, year=year, quarter=quarter, result=result,
              created_at=datetime.now(timezone.utc), files=[f.name for f in unpacked])
    RUNS[run.id] = run
    return _summary(run)


def _get(run_id: str) -> Run:
    run = RUNS.get(run_id)
    if run is None:
        raise HTTPException(404, "Run not found.")
    return run


def _summary(run: Run) -> dict:
    """What the user sees before paying: proof of work, not the numbers."""
    r = run.result
    by_type: dict[str, int] = {}
    for rd in r.review:
        if rd.status != DocStatus.REJECTED:
            by_type[rd.document.doc_type.value] = by_type.get(rd.document.doc_type.value, 0) + 1
    forms = [x.form for x in (r.income_tax, r.percentage_tax) if x.required]
    return {
        "run_id": run.id,
        "files": len(run.files),
        "counted": by_type,
        "needs_review": sum(1 for rd in r.review if rd.status == DocStatus.NEEDS_REVIEW),
        "rejected": sum(1 for rd in r.review if rd.status == DocStatus.REJECTED),
        "forms_ready": forms,
        "sawt_rows": len(r.sawt),
        "headline": (
            f"We found {by_type.get(DocType.SALES_INVOICE_ISSUED.value, 0)} invoices, "
            f"{by_type.get(DocType.EXPENSE_RECEIPT.value, 0)} expense receipts and "
            f"{by_type.get(DocType.FORM_2307.value, 0)} Form 2307s. "
            f"Your {' / '.join(forms) or 'quarterly'} computation is ready."
        ),
        "price_php": PRICE_PHP,
        "paid": run.paid,
        "demo": demo_mode(),
    }


@app.get("/runs/{run_id}")
def get_run(run_id: str):
    return _summary(_get(run_id))


@app.post("/runs/{run_id}/dev-pay")
def dev_pay(run_id: str):
    """Stand-in for the payment webhook. Disabled unless TAKATAX_DEV_PAYMENTS=1."""
    if os.environ.get("TAKATAX_DEV_PAYMENTS") != "1":
        raise HTTPException(404, "Not found.")
    run = _get(run_id)
    run.paid = True
    return {"paid": True}


def _require_paid(run_id: str) -> Run:
    run = _get(run_id)
    if not run.paid:
        raise HTTPException(402, f"Pay P{PRICE_PHP} via GCash/Maya to unlock this computation.")
    return run


@app.get("/runs/{run_id}/result")
def get_result(run_id: str):
    run = _require_paid(run_id)
    r = run.result
    return {
        "profile": run.profile.model_dump(mode="json"),
        "returns": [r.income_tax.model_dump(mode="json"), r.percentage_tax.model_dump(mode="json")],
        "documents": [
            {
                "file": rd.document.source_file,
                "type": rd.document.doc_type.value,
                "date": rd.document.doc_date.isoformat() if rd.document.doc_date else None,
                "number": rd.document.document_number,
                "issuer": rd.document.issuer_name,
                "amount": str(rd.document.total_amount or rd.document.tax_withheld),
                "status": rd.status.value,
                "reasons": rd.reasons,
            }
            for rd in r.review
        ],
        "sawt": r.sawt,
        "disclaimer": (
            "Computed from your uploaded documents under the NIRC as amended. Review the "
            "flagged items before filing. This is a computation tool, not tax advice."
        ),
    }


@app.get("/runs/{run_id}/sawt.csv", response_class=PlainTextResponse)
def get_sawt_csv(run_id: str):
    run = _require_paid(run_id)
    buf = io.StringIO()
    cols = ["seq", "payor_tin", "payor_branch", "payor_name", "atc", "kind", "income_payment", "tax_withheld"]
    w = csv.DictWriter(buf, fieldnames=cols)
    w.writeheader()
    w.writerows(run.result.sawt)
    return PlainTextResponse(buf.getvalue(), media_type="text/csv")


@app.get("/regime-compare")
def regime_compare(year: int, annual_gross: Decimal, annual_expenses: Decimal = Decimal("0"),
                   cost_of_sales: Decimal = Decimal("0"),
                   business_type: BusinessType = BusinessType.SERVICES,
                   compensation_income: Decimal = Decimal("0")):
    """Free calculator: which income tax option is cheapest this year?"""
    return [o.model_dump(mode="json") for o in compare_regimes(
        year, annual_gross, annual_expenses, cost_of_sales, business_type, compensation_income)]


_STATIC = Path(__file__).parent / "static" / "index.html"


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(_STATIC)
