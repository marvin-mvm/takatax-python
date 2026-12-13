# Takatax

> **The Python prototype of Takatax, built first (November 2026).** The live product is [github.com/marvin-mvm/takatax](https://github.com/marvin-mvm/takatax), running at [takatax.netlify.app](https://takatax.netlify.app).

Pay-per-run tax computation for Philippine sole proprietors and other self-filers. Upload your COR, invoices, receipts and Form 2307s (photos, PDFs or a ZIP). Get your return figures line by line, plus your **SAWT** schedule. ₱199 per run of up to 250 documents; every form computed from parsed documents is free. No parse, no fee. Bookkeepers and CPAs use the platform free; lenders and banks advertise contextually; researchers subscribe to anonymous industry trends through an MCP server.

- **Product plan** (pricing, reading pipeline, accounts, bookkeeper platform, community, legal checklist): [`docs/STRATEGY.md`](docs/STRATEGY.md)
- **Market sizing and projections** (sole proprietors, partners, full profit and loss, 36-month plan): [`docs/MARKET_RESEARCH.md`](docs/MARKET_RESEARCH.md)
- **PRD:** [`docs/PRD.md`](docs/PRD.md) · **MVP spec:** [`docs/MVP_SPEC.md`](docs/MVP_SPEC.md) · **Feasibility study:** [`docs/FEASIBILITY.md`](docs/FEASIBILITY.md)
- **UI spec** (Next.js on Node.js, design system): [`docs/UI_SPEC.md`](docs/UI_SPEC.md) · **Backend documentation:** [`docs/BACKEND.md`](docs/BACKEND.md)

This repository is the **prototype**: a tested Python tax engine, a single-model receipt reader, a FastAPI app and in-browser photo prep. The production plan (Next.js and Node.js on Netlify, Supabase, Flash → Haiku → Pro reader) is in the UI spec and backend documentation.

## How it works

```
COR (2303) ──► profile: TIN, regime, VAT status        (Claude vision, optional)
files/ZIP ───► extracted documents (JSON)              (Claude vision, structured outputs)
          ───► validation: period, duplicates, TIN matching, deductibility
          ───► rules engine: 1701Q (cumulative), 2551Q, SAWT   (pure Python, unit-tested)
          ───► paywall summary ──► pay ──► results
```

The model only **reads** documents. A deterministic rules engine decides what counts and computes the tax, so every number is reproducible and every excluded document comes with a reason.

| Path | What |
|---|---|
| `takatax/rules/rates.py` | Statutory rates, tables and deadlines (dated) |
| `takatax/rules/validation.py` | Per-document accept / needs review / reject, with reasons |
| `takatax/rules/engine.py` | 1701Q, 2551Q and SAWT computation |
| `takatax/rules/optimizer.py` | Free calculator comparing 8%, OSD and itemized |
| `takatax/extract/` | Claude extraction: prompts, schema, image preprocessing |
| `takatax/api.py` | FastAPI app (upload, summary, pay, result, SAWT CSV) |
| `takatax/static/index.html` | Minimal mobile-first UI |
| `web/photo-prep/photo-prep.js` | In-browser photo prep before upload: rotate, shrink, gentle contrast boost, blur/darkness/glare checks |

## Run it

```bash
pip install -e ".[dev]"
pytest                                   # 31 Python tests, no network needed

# Click-through demo with sample documents, no API key needed:
TAKATAX_DEMO=1 TAKATAX_DEV_PAYMENTS=1 uvicorn takatax.api:app

export ANTHROPIC_API_KEY=...             # or `ant auth login`
export TAKATAX_DEV_PAYMENTS=1            # enables the fake "pay" button
uvicorn takatax.api:app --reload         # http://localhost:8000
```

| Env var | Default | |
|---|---|---|
| `TAKATAX_MODEL` | `claude-sonnet-5-5` | Extraction model used by the prototype reader |
| `TAKATAX_EFFORT` | `medium` | Model effort (`low`/`medium`/`high`); tune against an eval |
| `TAKATAX_PRICE_PHP` | `199` | Price per run |
| `TAKATAX_DEV_PAYMENTS` | unset | `1` enables `POST /runs/{id}/dev-pay` |
| `TAKATAX_DEMO` | unset | `1` uses sample documents instead of reading uploads (no API key needed) |

Photo prep (runs in the browser, no dependencies):

```bash
cd web && npm test                       # 7 pixel-math tests (Node 20+)
python3 -m http.server 8000              # then open http://localhost:8000/photo-prep/demo.html
```

The free regime calculator:

```bash
curl 'localhost:8000/regime-compare?year=2026&annual_gross=1200000&annual_expenses=300000'
```

## Not built yet

The prototype predates some product decisions in the strategy doc. Still to build:

- The planned reader: Gemini Flash first, Claude Haiku recheck, Gemini Pro on disagreements, per-field confidence, arithmetic checks and the user review screen. The prototype reads with one Claude model.
- Per-run pricing in the app (₱199 per run of up to 250 documents, ₱2 per extra document, Premium at ₱800/month with 300 documents). The prototype charges per quarterly computation.
- 0619-E and 1601-EQ for withholding agents.
- Accounts (one per TIN), the free trial, the tracker and the document archive.
- The bookkeeper platform and the community.
- Wiring photo prep into the upload page.
- Real payments (PayMongo or Xendit GCash/Maya checkout + webhook). `/dev-pay` is a stand-in.
- Persistent storage and accounts (runs are in memory), and saved carryover between quarters.
- Annual ITR (1701A/1701), VAT (2550Q), depreciation, and income from bank/e-wallet statements.
- SAWT `.DAT` export (CSV only until the BIR layout is confirmed).
- HEIC conversion (iPhone photos must be JPEG for now; the error says so).

This is a computation tool, not tax advice. Have a CPA review the rules engine before launch.
