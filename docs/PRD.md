# Takatax — Product Requirements Document

| | |
|---|---|
| Version | 1.0 |
| Date | November 2026 |
| Status | Approved for MVP build |
| Related | [MVP_SPEC.md](MVP_SPEC.md) · [FEASIBILITY.md](FEASIBILITY.md) · [UI_SPEC.md](UI_SPEC.md) · [BACKEND.md](BACKEND.md) · [STRATEGY.md](STRATEGY.md) · [MARKET_RESEARCH.md](MARKET_RESEARCH.md) |

## 1. Purpose

Takatax turns photos of a Philippine taxpayer's documents (COR, invoices, receipts, Form 2307s) into the figures for their BIR returns, line by line, for a pay-as-you-go fee. It also gives bookkeepers and CPAs a free platform to serve their clients, earning from the parse runs those clients need.

## 2. Problem

- **Encoding is manual.** Existing tools still make users type every receipt's TIN and amount.
- **Subscriptions don't fit.** Sole proprietors and freelancers prefer paying per use; competing tools charge monthly.
- **The rules are easy to get wrong.** Common misunderstandings (receipts under OSD or 8%, 2551Q for 8% filers, the cumulative 1701Q) lead to wrong figures and penalties. See STRATEGY.md section 2.
- **Bookkeepers spend hours encoding** for each client at every deadline.

## 3. Goals and non-goals

**Goals**
1. Produce correct return figures from uploaded documents, with every excluded document explained.
2. Charge only when documents are read: ₱199 per run of up to 250 documents.
3. Keep AI cost under control in the worst case (every run maxed, half of documents needing a recheck).
4. Reach **0.1% of sole proprietors by month 12** (1,127 customers) and **1.4% by month 36** (15,779).
5. Onboard **1,608 bookkeeper and CPA partners by month 36**.

**Non-goals**
- Filing returns with the BIR or touching the BIR's software (no eFPS/eBIRForms automation; no TSP certification for now).
- Tax advice. Takatax is a computation tool.
- Holding or routing money between taxpayers and bookkeepers.
- Selling personal data.

## 4. Users

| Persona | Description | Main need |
|---|---|---|
| **Sole proprietor** (primary) | Owner of an operating micro business (store, clinic, service shop); ~1,127,058 nationally, ~201,743 in NCR (PSA 2023 List of Establishments) | Monthly and quarterly figures without encoding receipts |
| Withholding agent | A sole proprietor paying rent or contractors | 0619-E and 1601-EQ figures on top of their own returns |
| Freelancer / professional (upside) | Self-employed, often on the 8% option; ~1.5M estimated (no official count) | Income tracking, 2307s, cumulative 1701Q |
| **Bookkeeper** (partner) | BIR-accredited tax agent (5,358 on the Feb 2022 list) | Serve more clients in less time |
| **CPA** (partner) | ~200,000 registered; partners assumed at half the bookkeeper count | Same, plus review services |
| Advertiser | Lenders and banks | Reach verified small-business owners, contextually |

## 5. Scope summary

| Area | MVP (month 1) | Phase 2 (from month 7) |
|---|---|---|
| Account per TIN from COR, tax option per year | ✓ | |
| Free trial (10 documents, once per TIN) | ✓ | |
| Upload with photo prep (rotate, shrink, quality check) | ✓ | |
| Parse runs: ₱199 / 250 documents, ₱2 per extra | ✓ | |
| Reading pipeline Flash → Haiku → Pro + arithmetic checks | ✓ | |
| Review screen | ✓ | |
| Returns: 1701Q, 2551Q, 0619-E, 1601-EQ, annual; SAWT | ✓ | |
| Tracker and deadline reminders | ✓ | |
| Archive (300 MB free), storage add-on, Premium | ✓ | |
| Bookkeeper access (grant, revoke, client list, partner price ₱149) | ✓ | |
| Bookkeeper directory, verification badges, reviews | | ✓ |
| Boosts (₱99 per 7 days) | | ✓ |
| Lender and bank ads (contextual) | | ✓ |
| Community (anonymous questions, verified answers, chat) | | ✓ |
| Income summary sharing with lenders (free, user-initiated) | | ✓ |

## 6. Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-1 | A user creates an account by uploading a COR; the system reads TIN, name, RDO, tax types and asks the user to confirm. One account per TIN. | Must |
| FR-2 | The user sets their income tax option per year (8%, graduated + OSD, graduated + itemized). | Must |
| FR-3 | Each TIN gets one free trial run of up to 10 documents with full results. A daily global trial cap applies. | Must |
| FR-4 | Uploads accept photos and PDFs (max 10 MB each). Photos are rotated, shrunk and quality-checked in the browser; blurry, dark or glary photos prompt a retake or "use anyway". | Must |
| FR-5 | Before payment the user sees the document count and the price: ₱199 for up to 250 documents (₱149 when run by a partner), plus ₱2 per extra document. | Must |
| FR-6 | No AI reading happens before payment (or the trial). Enforced server-side. | Must |
| FR-7 | Documents are read Flash → Haiku recheck → Pro on disagreement, with per-field confidence and arithmetic checks; spot checks on 2–5% of accepted documents. | Must |
| FR-8 | Documents still unsure go to a review screen where the user confirms or corrects only the flagged fields. | Must |
| FR-9 | The engine computes every return the documents feed (1701Q cumulative, 2551Q, 0619-E, 1601-EQ, annual) and the SAWT, with reasons for every excluded document. Computation is free. | Must |
| FR-10 | Results are visible only for paid runs (or the trial), enforced by database rules. | Must |
| FR-11 | The tracker shows deadlines, what's filed and paid this year, and income against the ₱3M threshold; reminders by email/SMS. | Must |
| FR-12 | Archive: 300 MB free; storage add-on ₱250 per 5 GB per 30 days; Premium ₱800 per month with 15 GB and 300 documents read; no auto-renewal; lapse handled with a 60-day grace period. | Must |
| FR-13 | Account owners grant and revoke bookkeeper access; every partner action is logged. | Must |
| FR-14 | Payments through GCash and Maya (PayMongo or Xendit) with verified webhooks; money-back if documents can't be read. | Must |
| FR-15 | Bookkeeper directory with verified badges (accreditation, PRC licence, registration) and reviews from linked clients only. | Phase 2 |
| FR-16 | Boosts: 7-day paid placements by city/RDO, labelled "Sponsored", only for partners above a minimum rating. | Phase 2 |
| FR-17 | Lender and bank ads: contextual placements, labelled "Sponsored", never targeted using tax data. | Phase 2 |
| FR-18 | Community: anonymous posts (auto-blurred, public by default or members-only, deletable not editable); only verified partners answer; no paid answers; users start chats with partners only; chats can't be deleted and follow a retention period. | Phase 2 |
| FR-19 | Users share an income summary with a lender of their choice, free. | Phase 2 |

## 7. Non-functional requirements

| ID | Requirement |
|---|---|
| NFR-1 Accuracy | ≥ 98% exact match on amounts and TINs for accepted documents (measured on a 200-document test set and by spot checks); under 5% of documents reaching user review. |
| NFR-2 Speed | A maxed 250-document run completes reading in under 15 minutes at normal load; progress visible live. |
| NFR-3 Cost | AI cost per document ≤ ₱0.32 in the worst case; daily spend cap with automatic pause. |
| NFR-4 Privacy | Data Privacy Act compliance: consent per purpose, encryption, row-level security, audit log, account deletion, breach procedure. |
| NFR-5 Availability | 99.5% monthly uptime; queue absorbs deadline peaks. |
| NFR-6 Accessibility | WCAG 2.2 AA; works on low-end Android over 4G. |
| NFR-7 Reproducibility | Every return stores the engine version used. |

## 8. Pricing and revenue model

The customer mix follows a **900 : 100 split** (90% regular, 10% Premium), with **50 of every 900 regular users** buying a storage add-on.

| Product | Price | Notes |
|---|---|---|
| Parse run | ₱199, up to 250 documents | Any time; every form its documents feed |
| Extra documents | ₱2 each | Beyond the run's allowance |
| Partner client run | ₱149, up to 250 documents | Run by a bookkeeper or CPA partner |
| Premium | ₱800 per month | 15 GB storage + 300 documents read per month |
| Storage add-on | ₱250 per 5 GB per month | Storage only |
| All returns, the tracker, the calculator | Free | No parse, no fee |
| **Secondary:** bookkeeper and CPA boosts | ₱99 per 7 days | From month 7; assumed 15% of partners boosting continuously |
| **Secondary:** lender and bank ads | ~₱150 per 1,000 sold impressions | From month 7; contextual; assumed 12 ad views per account per month, 60% sold |

**Headline projections** (36 months, every run maxed; full model in FEASIBILITY.md):

| | Worst case (50-50) | Best case (80-20) |
|---|---|---|
| Revenue, 36 months | ₱46.68M | ₱46.68M |
| Net profit, year 1 | ₱1.33M | ₱1.52M |
| Net profit, year 2 | ₱2.09M | ₱2.74M |
| Net profit, year 3 | ₱6.62M | ₱8.57M |
| **Net profit, 36 months** | **₱10.04M** | **₱12.83M** |

Year 1 counts only AI and cloud costs (launch marketing, people and equipment funded separately); years 2–3 include marketing 15%, other operating 5%, staff 10%, equipment 5% and payment fees.

## 9. Success metrics

| Metric | Target |
|---|---|
| Direct customers | 1,127 by month 12; 4,217 by month 24; 15,779 by month 36 |
| Partners | 536 by month 12; 1,072 by month 24; 1,608 by month 36 |
| Trial → paid conversion | ≥ 25% (to validate in the first 3 months) |
| Monthly churn | ≤ 2% |
| Share of documents reaching user review | < 5% |
| Parsing split | 80-20 or better by month 12 |
| AI cost as share of revenue | ≤ 31% (worst-case model, years 2–3) |

## 10. Release plan

| Milestone | Content |
|---|---|
| M0: build (12 weeks before month 1) | MVP scope in section 5; model test on 200 documents; CPA review of the engine; legal checklist |
| Month 1: launch | MVP live; free calculator; recruit first bookkeeper partners |
| Month 7: phase 2 | Directory, verification, reviews, boosts, lender and bank ads, community |
| Month 13+ | Growth phase (~11.6% monthly customer growth); native app with document scanner |

Calendar anchor (STRATEGY.md): soft launch around the Jan 25, 2027 Q4 2551Q deadline; main push for the Apr 15, 2027 annual return season.

## 11. Dependencies

Gemini API (Flash, Pro), Anthropic API (Haiku), Supabase, Netlify, PayMongo or Xendit, a partner CPA for engine review, a Philippine tax lawyer for the legal checklist.

## 12. Risks

| Risk | Mitigation |
|---|---|
| Misread amounts reach a return | Per-field confidence, arithmetic checks, Haiku/Pro escalation, spot checks, user review, CPA-reviewed engine |
| AI cost overrun | Maxed-run pricing already modelled at worst case; daily spend cap; photo prep to move toward 80-20 |
| Regulatory (Data Privacy Act, BIR) | No filing on users' behalf; consent per purpose; lawyer review; BIR ruling if scope changes |
| Slow acquisition | Free calculator and community for organic reach; bookkeeper partners as a channel; marketing 15% from year 2 |
| Year-1 funding | Year-1 model excludes launch costs; secure startup capital (see FEASIBILITY.md section 7) |
| Competitors adopt pay-per-run | Partner network, tracker history and archive as switching costs |

## 13. Open questions

1. Prices VAT-inclusive or VAT added once Takatax is VAT-registered (year 2 in the model)?
2. Real trial conversion and churn: validate in the first quarter.
3. Real share of freelancers registered with the BIR (upside segment).
4. Boost uptake and ad fill: validate after phase 2 launch.
