import io
import zipfile
from datetime import date
from decimal import Decimal as D

import pytest
from fastapi.testclient import TestClient

from takatax.api import app
from takatax.extract.schema import LLMRegistration
from takatax.models import DocType, ExtractedDocument, WithholdingKind

ME = "123-456-789-000"


class FakeExtractor:
    """Maps file names to canned documents, so the API flow is tested without the network."""

    def __init__(self):
        self.seen = []

    def read_registration(self, file):
        return LLMRegistration(
            is_cor=True, tin=ME, registered_name="Juan Dela Cruz", rdo_code="050",
            tax_types=["Income Tax"], vat_registered=False, eight_percent_indicated=True,
            business_type="services",
        )

    def extract_documents(self, files, profile):
        self.seen = [f.name for f in files]
        out = []
        for f in files:
            if "2307" in f.name:
                out.append(ExtractedDocument(
                    source_file=f.name, doc_type=DocType.FORM_2307, document_number="A1",
                    issuer_name="Client Inc", issuer_tin="987-654-321-000", recipient_tin=ME,
                    period_to=date(2026, 3, 31), income_payment=D("400000"), tax_withheld=D("20000"),
                    atc="WI011", withholding_kind=WithholdingKind.INCOME))
            else:
                out.append(ExtractedDocument(
                    source_file=f.name, doc_type=DocType.SALES_INVOICE_ISSUED, document_number=f.name,
                    doc_date=date(2026, 2, 1), issuer_tin=ME, total_amount=D("200000")))
        return out


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("TAKATAX_DEV_PAYMENTS", "1")
    app.state.extractor = FakeExtractor()
    yield TestClient(app)
    app.state.extractor = None


def _zip(names):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for n in names:
            z.writestr(n, b"fake")
        z.writestr("__MACOSX/._inv1.jpg", b"junk")
        z.writestr("notes.txt", b"ignored")
    return buf.getvalue()


def test_full_flow_cor_zip_paywall_result(client):
    files = [("files", ("q1.zip", _zip(["inv1.jpg", "inv2.jpg"]), "application/zip")),
             ("files", ("bir2307.pdf", b"fake", "application/pdf"))]
    r = client.post("/runs", data={"year": "2026", "quarter": "1"}, files=files + [
        ("cor", ("cor.jpg", b"fake", "image/jpeg"))])
    assert r.status_code == 200, r.text
    s = r.json()
    assert app.state.extractor.seen == ["inv1.jpg", "inv2.jpg", "bir2307.pdf"]
    assert s["forms_ready"] == ["1701Q"]  # 8% read off the COR: no 2551Q
    assert "2 invoices" in s["headline"] and "1 Form 2307s" in s["headline"]
    assert "amount_payable" not in r.text

    run_id = s["run_id"]
    assert client.get(f"/runs/{run_id}/result").status_code == 402
    assert client.post(f"/runs/{run_id}/dev-pay").status_code == 200

    res = client.get(f"/runs/{run_id}/result").json()
    it = res["returns"][0]
    # (400k - 250k) * 8% = 12,000 - 20,000 CWT => overpaid, nothing to pay
    assert it["form"] == "1701Q" and it["amount_payable"] == "0.00"
    assert res["profile"]["name"] == "Juan Dela Cruz"
    csv = client.get(f"/runs/{run_id}/sawt.csv").text
    assert "987654321,000,Client Inc,WI011" in csv


def test_regime_required_without_cor(client):
    r = client.post("/runs", data={"year": "2026", "quarter": "1", "tin": ME},
                    files=[("files", ("inv1.jpg", b"x", "image/jpeg"))])
    assert r.status_code == 422
    assert "8_percent" in r.json()["detail"]


def test_dev_pay_disabled_by_default(monkeypatch, client):
    r = client.post("/runs", data={"year": "2026", "quarter": "1", "tin": ME, "regime": "graduated_osd"},
                    files=[("files", ("inv1.jpg", b"x", "image/jpeg"))])
    assert r.json()["forms_ready"] == ["1701Q", "2551Q"]
    monkeypatch.delenv("TAKATAX_DEV_PAYMENTS")
    assert client.post(f"/runs/{r.json()['run_id']}/dev-pay").status_code == 404


def test_regime_compare(client):
    r = client.get("/regime-compare", params={"year": 2026, "annual_gross": "1200000"})
    assert r.json()[0]["regime"] == "8_percent"


def test_index_served(client):
    assert "Takatax" in client.get("/").text


def test_demo_mode_without_api_key(monkeypatch):
    monkeypatch.setenv("TAKATAX_DEMO", "1")
    monkeypatch.setenv("TAKATAX_DEV_PAYMENTS", "1")
    app.state.extractor = None
    c = TestClient(app)
    r = c.post("/runs", data={"year": "2026", "quarter": "3"},
               files=[("files", ("a.jpg", b"x", "image/jpeg")), ("cor", ("cor.jpg", b"x", "image/jpeg"))])
    s = r.json()
    assert s["demo"] is True and s["needs_review"] >= 1 and s["rejected"] >= 2
    c.post(f"/runs/{s['run_id']}/dev-pay")
    res = c.get(f"/runs/{s['run_id']}/result").json()
    assert res["returns"][0]["required"] is True
