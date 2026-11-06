# Takatax: product and strategy notes

*Review of the original brief, November 2026. Figures marked "verify" need checking against a primary source before launch.*

## 1. Verdict

The core idea is sound. Pay-per-filing pricing, upload instead of typing, and output that matches the BIR form are a real gap for Filipino freelancers and professionals. But the brief has the tax logic wrong in several places, and fixing it changes **who the product is for and what they upload**:

> For most freelancers (8% or 40% OSD filers), expense receipts change nothing. Their tax depends only on income and Form 2307s. The receipt shoebox matters only to the itemized-deduction segment: doctors and dentists with clinics, and small businesses with real costs.

So keep the "dump everything" UX. Have the engine sort what counts and **say why** ("you uploaded 45 receipts; under the 8% option none of them reduce your tax"). Build the paid product around income + 2307s + the cumulative math + the SAWT, and treat expense receipts as an upsell for itemized filers.

## 2. Corrections to the brief

| Brief says | Actually | What the code does |
|---|---|---|
| Meals can be claimed under OSD but not 8% | **Neither** 8% nor OSD uses receipts. OSD is a flat 40% of gross (gross *income* for sellers of goods). Only itemized deductions use receipts. Client meals are "representation", capped at 1% of net revenue (services) or 0.5% of net sales (goods), per RR 10-2002. Personal meals are never deductible. | `rules/engine.py` `totals()` ignores expenses unless the regime is itemized, and applies the R&E cap. `validation.py` rejects expense receipts for 8%/OSD filers with an explanation. |
| "Your 2551Q / 1701Q calculation is ready" | **8% filers don't file 2551Q**: the 8% is in lieu of both graduated income tax and percentage tax. VAT-registered taxpayers file 2550Q instead. | `_compute_2551q` returns `required=False` with the reason. |
| Quarterly calculation (implied: per quarter) | **1701Q is cumulative** (Jan 1 to the end of the quarter, minus earlier payments and credits). **There is no Q4 1701Q**: Q4 goes in the annual 1701/1701A, due April 15. 2551Q *is* per quarter and is filed for all four quarters. | `run_quarter` computes year-to-date. It either estimates prior payments from the documents or takes `Carryover` figures from the user's filed returns. |
| Generate Alphalist .DAT files | For your users (payees), the attachment is the **SAWT** (Summary Alphalist of Withholding Taxes), listing the 2307s they claim. QAP/1604-E alphalists are for withholding agents, not your users. | `sawt_rows()` builds the schedule; `/runs/{id}/sawt.csv` exports it. The `.DAT` writer is deliberately **not** guessed: take the exact layout from BIR's current Alphalist Data Entry/Validation Module output before building it. |
| Users upload Official Receipts | Since the EOPT Act (RA 11976, 2024), the **invoice** is the primary document for both goods and services. ORs are supplementary. Users will still have both. | The extraction prompt handles invoices, ORs and cash register receipts. |
| Map to "Box 14A, Box 18" | Item numbers change between form versions. | Lines carry the **label printed on the form**. Add item numbers only after checking the current eBIRForms version (verify). |
| COR sets the rules engine | The COR reliably gives TIN, RDO, VAT vs non-VAT and tax types. The **8% election often isn't on it**: it's made on the Q1 return. OSD vs itemized is never on the COR. | The COR pre-fills the profile, and 8% is accepted only when the COR says so explicitly. Otherwise the user picks their option, a one-tap question. |
| Claude 3.5 Sonnet / GPT-4o-mini | Both are superseded. | `ClaudeExtractor` defaults to `claude-sonnet-5-5` (override with `TAKATAX_MODEL`). See cost notes below. |

Also encoded: the 2023+ graduated table (the 2018 to 2022 table is kept for back years), the percentage tax rate of 1% from Jul 2020 to Jun 2023 and 3% after, the ₱250k reduction only for purely self-employed 8% filers, the ₱3M ceiling for 8%/non-VAT, and the 1701Q (May/Aug/Nov 15) and 2551Q (25 days after quarter end) deadlines.

## 3. Segments: who uploads what

| Segment | Files | Receipts matter? | Real pain | Willingness to pay |
|---|---|---|---|---|
| **8% freelancers** (likely the majority; verify with a survey) | 1701Q x3 + annual | No | Tracking income across clients and platforms; collecting 2307s; SAWT; the cumulative math | ₱149 to ₱199/run |
| **Foreign-client freelancers** (Upwork, Payoneer, Wise, PayPal) | same | No | Income isn't on invoices at all; it's in **bank and e-wallet statements**. There are no 2307s. | Same, plus a big "am I even compliant?" worry |
| **Graduated + OSD** | 1701Q x3 + 2551Q x4 + annual | No | Same as 8%, plus percentage tax and 2307s with percentage tax withheld | ₱199 |
| **Itemized: clinics, small businesses** | same | **Yes**, the shoebox | Encoding hundreds of receipts; knowing what's deductible; caps | ₱349 to ₱499/run (the brief's pitch fits here) |

Roadmap implication: **statement ingestion** (GCash, Maya, BPI/BDO PDFs, Payoneer and Wise exports) is probably worth more than better receipt OCR for the largest segment.

## 4. Pricing and unit economics

Filings per year for a non-VAT individual: 3 x 1701Q + 4 x 2551Q (none for 8%) + 1 annual ITR. Suggested ladder, still well under any subscription:

- **Quarter run** ₱199: the 1701Q and 2551Q for one quarter.
- **Q4 percentage tax only** ₱99: due Jan 25.
- **Annual ITR (1701A)** ₱499: the highest-intent moment of the year (April). Not built yet; next priority.
- **Season pass** ₱799/year: everything. Its main purpose is to anchor the per-run prices as fair.
- **Itemized tier**: +₱150/run when expense receipts are counted.

**AI cost per file (estimate; measure on real traffic):** a 2000px receipt photo is roughly 2 to 5k input tokens, plus about 1k of output and thinking. On Claude Sonnet 5.5 ($2 / $10 per million tokens) that's about **$0.01 to $0.02 per file**, or **$0.50 to $1.00 for 50 files (about ₱30 to ₱60)**. At ₱199, after payment fees (verify PayMongo/Xendit GCash rates, typically a few percent), gross margin is roughly **65 to 80%**. That's lower than the brief's 85 to 90%, but healthy. Two levers:

1. **Claude Haiku 5.5** ($0.10 / $0.50) is about 20x cheaper. Switch only after it matches Sonnet on a labelled eval set: 200+ real, consented PH receipts and 2307s, including faded thermal paper, handwritten ORs and crumpled photos.
2. **Message Batches** (50% off) if users accept "results by email within the hour".

## 5. Risks and must-dos before launch

- **Data Privacy Act (RA 10173):** TINs and income are personal information. You need a privacy notice, explicit consent (including for cross-border processing by an offshore AI API), processor agreements, and an NPC registration check. Raw images are never stored: the API reads, extracts and drops them. Keep it that way, and add a TTL on run results.
- **Liability:** position it as a *computation tool*, not tax advice (the disclaimer ships with every result). Show every excluded document and the reason. Consider a **"CPA review" add-on** (₱500 to ₱1,000, revenue share with partner CPAs). It answers the trust objection and gives you a distribution channel.
- **Extraction errors:** the rules engine is deterministic and unit-tested. Extraction is not, so low-confidence reads are flagged for review, never silently counted. Track extraction accuracy as a release gate.
- **Rule changes:** rates live in one file (`rules/rates.py`) as dated tables, so past quarters stay reproducible.
- **Competitive response:** incumbents can add per-run pricing. Your moat is distribution, trust and **carryover**: once a user's Q1 figures are stored, their Q2 and Q3 runs need only new documents (`Carryover` is already supported).

## 6. Go-to-market timing

Today is **Nov 6, 2026**. The Q3 1701Q is due **Nov 15**, too soon to launch for. The next windows:

| Date | Event | Play |
|---|---|---|
| Jan 25, 2027 | Q4 2551Q | Soft launch with OSD/graduated users (cheap ₱99 product, low risk) |
| **Apr 15, 2027** | **Annual ITR + Q1 regime choice season** | Main launch: annual 1701A + **free "8% vs OSD vs itemized" calculator** (`/regime-compare`) as the lead magnet |
| May 15, 2027 | Q1 1701Q; the 8% election is locked in | Convert calculator users |
| Aug 15 / Nov 15 | Q2 / Q3 1701Q | Retention via carryover + deadline SMS/email reminders |

Channels: Filipino freelancer Facebook groups and communities, professional associations (dental, medical, real-estate broker groups), CPA partners, and short "8% vs OSD explained" videos. The deadline calendar is your content calendar.

## 7. Validate next (cheap, before more code)

1. Survey 50 target users: which regime are they on, how many 2307s do they get, how do they get paid (local clients vs foreign platforms), and what do they pay today?
2. Collect 200 consented real documents; build the extraction eval; decide Sonnet vs Haiku.
3. Get a CPA to review `rules/engine.py` against 10 real filed returns (paid engagement, also a channel partner).
4. Confirm the SAWT `.DAT` layout from BIR's current module, and the current form-item numbering.
5. Pick a payment provider (PayMongo or Xendit for GCash/Maya) and replace `/dev-pay` with checkout + a signed webhook.
