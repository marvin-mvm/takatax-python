# Takatax — Product Requirements Document

| | |
|---|---|
| Version | 1.1 |
| Date | November 2026 |
| Status | Approved for MVP build |
| Related | [MVP_SPEC.md](MVP_SPEC.md) · [FEASIBILITY.md](FEASIBILITY.md) · [UI_SPEC.md](UI_SPEC.md) · [BACKEND.md](BACKEND.md) · [STRATEGY.md](STRATEGY.md) · [MARKET_RESEARCH.md](MARKET_RESEARCH.md) |

## 1. Purpose

Takatax turns photos of a Philippine taxpayer's documents (COR, invoices, receipts, Form 2307s) into the figures for their BIR returns, line by line, for a pay-as-you-go fee. It gives bookkeepers and CPAs a free platform to serve their clients, earning from the parse runs those clients need. From consented, aggregated data it offers researchers monthly and quarterly industry trends for Philippine micro businesses, years ahead of official annual statistics.

## 2. Problem

- **Encoding is manual.** Existing tools still make users type every receipt's TIN and amount.
- **Subscriptions don't fit.** Sole proprietors and freelancers prefer paying per use; competing tools charge monthly.
- **The rules are easy to get wrong.** Common misunderstandings (receipts under OSD or 8%, 2551Q for 8% filers, the cumulative 1701Q) lead to wrong figures and penalties. See STRATEGY.md section 2.
- **Bookkeepers spend hours encoding** for each client at every deadline.
- **Micro-business data arrives late.** The PSA's Annual Survey of Philippine Business and Industry publishes preliminary results two years after the reference year; its quarterly survey covers leading industry groups, not micro businesses. Researchers have no timely view of which small-business industries are growing.

## 3. Goals and non-goals

**Goals**
1. Produce correct return figures from uploaded documents, with every excluded document explained.
2. Charge only when documents are read: ₱199 per run of up to 250 documents.
3. Keep AI cost under control in the worst case (every run maxed, half of documents needing a recheck).
4. Reach **0.1% of sole proprietors by month 12** (1,127 direct customers) and **1.4% by month 36** (15,779).
5. Onboard **1,608 partners by month 36**.
6. Launch paid research access in month 13 and reach **30 research subscribers by month 36**.

**Non-goals**
- Filing returns with the BIR or touching the BIR's software (no eFPS/eBIRForms automation; no TSP certification for now).
- Tax advice. Takatax is a computation tool.
- Holding or routing money between taxpayers and bookkeepers.
- Selling or exposing personal data. Researchers receive only aggregates; no locations, no individual records.

## 4. Users and roles

### 4.1 Definitions

These terms are used the same way in every Takatax document and in the financial model.

| Term | Definition |
|---|---|
| **Visitor** | Anyone using public pages without signing in: the home page, the 8% vs OSD calculator, public community posts, the quarterly report. |
| **User** | A person with a Takatax login. One user can hold several roles (for example, a bookkeeper who also owns their own taxpayer account). |
| **Account** | A taxpayer's workspace for exactly **one TIN**, created from that TIN's COR. Documents, returns, payments and storage belong to the account. |
| **Account owner** | The user who created the account. Only the owner can pay for it, grant or revoke partner access, export or delete it. |
| **Taxpayer types** (of an account) | **Sole proprietor**: a self-employed individual registered with the BIR who runs a business, usually a micro enterprise (store, clinic, service shop). The primary target. **Withholding agent**: a sole proprietor who withholds tax on payments (rent, contractors) and files 0619-E and 1601-EQ. **Freelancer / professional**: a self-employed individual selling services, often on the 8% option. Upside, not in the plan's targets. |
| **Trial user** | An account owner who has used only the free trial (10 documents, once per TIN). Not counted as a customer. |
| **Direct customer** | An account owner who paid in the month for at least one parse run, a Premium month or a storage month. Counted monthly; the plan's customer targets count direct customers only. |
| **Regular customer** | A direct customer who pays per run (₱199 per run of up to 250 documents). 90% of direct customers in the model. |
| **Premium customer** | A direct customer on the ₱800 monthly plan (15 GB, 300 documents a month). 10% of direct customers in the model. |
| **Storage add-on customer** | A regular customer who also buys ₱250 per 5 GB per month: 50 of every 900 regular customers in the model. |
| **Partner** | A user registered as a **bookkeeper** (BIR-accredited tax agent) or a **CPA** (PRC-licensed), verified by Takatax. Partners use the platform free. |
| **Partner client** | An account that granted a partner access and whose runs the partner pays for at the partner price (₱149 per run of up to 250 documents). Counted separately from direct customers; the model assumes one partner client per partner. |
| **Advertiser** | A lender or bank buying contextual ad placements. An organisation, not a taxpayer; sees only campaign reports. |
| **Research subscriber** | An individual researcher or organisation (university, think tank, bank research unit, consultancy, investor, local government) paying for access to aggregate industry trends through the Takatax MCP server. Sees no personal data, no individual records and no locations. |
| **Staff** | Takatax employees. Access to account data only for support or reported problems, and every access is logged. |

### 4.2 Personas

| Persona | Role | Size of the group | Main need |
|---|---|---|---|
| Sole proprietor (primary) | Account owner | ~1,127,058 operating micro enterprises nationally; ~201,743 in NCR (PSA 2023 List of Establishments) | Monthly and quarterly figures without encoding receipts |
| Withholding agent | Account owner | Subset of sole proprietors paying rent or contractors | 0619-E and 1601-EQ figures on top of their own returns |
| Freelancer / professional (upside) | Account owner | ~1.5M estimated (SSS–DICT); no official count | Income tracking, 2307s, cumulative 1701Q |
| Bookkeeper | Partner | 5,358 BIR-accredited tax agents (Feb 2022); target 20% = 1,072 | Serve more clients in less time |
| CPA | Partner | ~200,000 registered; target fixed at half the bookkeeper partners = 536 | Same, plus review services |
| Lender or bank | Advertiser | Banks, lending and financing companies | Reach verified small-business owners, contextually |
| Researcher | Research subscriber | Universities, think tanks, bank research units, consultancies, investors, local governments | Timely industry trends for micro businesses |

## 5. Scope summary

| Area | MVP (month 1) | Phase 2 (month 7) | Phase 3 (month 13) |
|---|---|---|---|
| Account per TIN from COR, tax option per year | ✓ | | |
| Free trial (10 documents, once per TIN) | ✓ | | |
| Upload with photo prep (rotate, shrink, quality check) | ✓ | | |
| Parse runs: ₱199 / 250 documents, ₱2 per extra | ✓ | | |
| Reading pipeline Flash → Haiku → Pro + arithmetic checks | ✓ | | |
| Review screen | ✓ | | |
| Returns: 1701Q, 2551Q, 0619-E, 1601-EQ, annual; SAWT | ✓ | | |
| Tracker and deadline reminders | ✓ | | |
| Archive (300 MB free), storage add-on, Premium | ✓ | | |
| Partner access (grant, revoke, client list, ₱149 partner runs) | ✓ | | |
| Research consent (opt-in) collected at sign-up | ✓ | | |
| Bookkeeper directory, verification badges, reviews | | ✓ | |
| Boosts (₱99 per 7 days) | | ✓ | |
| Lender and bank ads (contextual) | | ✓ | |
| Community (anonymous questions, verified answers, chat) | | ✓ | |
| Income summary sharing with lenders (free, user-initiated) | | ✓ | |
| Research MCP server (paid) | | | ✓ |
| Quarterly industry report (free, general, no locations) | | | ✓ |

Research consent is collected from month 1 so that 12 months of history exist when research access launches.

## 6. Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-1 | A user creates an account by uploading a COR; the system reads TIN, name, RDO, tax types, line of business (PSIC) and asks the user to confirm. One account per TIN. | Must |
| FR-2 | The account owner sets the income tax option per year (8%, graduated + OSD, graduated + itemized). | Must |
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
| FR-13 | Account owners grant and revoke partner access; every partner action is logged. | Must |
| FR-14 | Payments through GCash and Maya (PayMongo or Xendit) with verified webhooks; money-back if documents can't be read. | Must |
| FR-15 | At sign-up, a separate, optional consent lets the account's figures be included in anonymous industry statistics. Withdrawable at any time; withdrawal removes the account from future aggregates. | Must |
| FR-16 | Bookkeeper directory with verified badges (accreditation, PRC licence, registration) and reviews from linked clients only. | Phase 2 |
| FR-17 | Boosts: 7-day paid placements by city/RDO, labelled "Sponsored", only for partners above a minimum rating. | Phase 2 |
| FR-18 | Lender and bank ads: contextual placements, labelled "Sponsored", never targeted using tax data. | Phase 2 |
| FR-19 | Community: anonymous posts (auto-blurred, public by default or members-only, deletable not editable); only verified partners answer; no paid answers; users start chats with partners only; chats can't be deleted and follow a retention period. | Phase 2 |
| FR-20 | Account owners share an income summary with a lender of their choice, free. | Phase 2 |
| FR-21 | **Research MCP server:** subscribers connect any MCP-compatible AI client with an API key and query industry trends by month or quarter: which industries are growing, median receipts index, share of businesses growing, same-business growth, filing activity, tax-option mix. National level by industry (PSIC section/division) only: **no locations**, no individual records, no exact amounts. | Phase 3 |
| FR-22 | **Privacy rules for all research outputs:** only consented accounts; any group under 20 businesses is suppressed; figures are indices, medians and shares, rounded; same-business comparisons so platform growth isn't mistaken for business growth; methodology and sample size published with every figure; terms forbid re-identification; every query logged. | Phase 3 |
| FR-23 | **Quarterly industry report:** a general report published free each quarter (top-growing and slowing industries, national only, no locations), as a public page and PDF. | Phase 3 |

## 7. Non-functional requirements

| ID | Requirement |
|---|---|
| NFR-1 Accuracy | ≥ 98% exact match on amounts and TINs for accepted documents (measured on a 200-document test set and by spot checks); under 5% of documents reaching user review. |
| NFR-2 Speed | A maxed 250-document run completes reading in under 15 minutes at normal load; progress visible live. |
| NFR-3 Cost | AI cost per document ≤ ₱0.32 in the worst case; daily spend cap with automatic pause. |
| NFR-4 Privacy | Data Privacy Act compliance: consent per purpose, encryption, row-level security, audit log, account deletion, breach procedure. Research outputs follow FR-22. |
| NFR-5 Availability | 99.5% monthly uptime; queue absorbs deadline peaks. |
| NFR-6 Accessibility | WCAG 2.2 AA; works on low-end Android over 4G. |
| NFR-7 Reproducibility | Every return stores the engine version used; every research figure stores its period, sample size and method version. |
| NFR-8 Data freshness | Monthly research figures available by the 20th of the following month (after the 0619-E and 2551Q deadlines). |

## 8. Pricing and revenue model

Direct customers follow a **900 : 100 split** (90% regular, 10% Premium), with **50 of every 900 regular customers** buying a storage add-on.

| Product | Who pays | Price | Notes |
|---|---|---|---|
| Parse run | Account owner | ₱199, up to 250 documents | Any time; every form its documents feed |
| Extra documents | Account owner | ₱2 each | Beyond the run's allowance |
| Partner client run | Partner | ₱149, up to 250 documents | |
| Premium | Account owner | ₱800 per month | 15 GB storage + 300 documents read per month |
| Storage add-on | Account owner | ₱250 per 5 GB per month | Storage only |
| All returns, the tracker, the calculator, the quarterly report | — | Free | No parse, no fee |
| **Secondary:** boosts | Partner | ₱99 per 7 days | From month 7; assumed 15% of partners boosting continuously |
| **Secondary:** lender and bank ads | Advertiser | ~₱150 per 1,000 sold impressions | From month 7; contextual; assumed 12 ad views per account per month, 60% sold |
| **Third:** research access (MCP) | Research subscriber | ₱2,500/month academic; ₱9,900/month professional | From month 13; assumed 3 subscribers rising to 30 by month 36, half academic, half professional (average ₱6,200) |

**Future stream (not modelled):** a premium monthly newsletter anyone can subscribe to, Takatax user or not, with the same monthly industry details in a fixed, general format. The MCP server stays the granular option for advanced users, possibly moving to pay-as-you-go pricing.

Research pricing is set below the main international benchmark (Statista Starter at about $199 ≈ ₱12,500 per month) because the dataset is narrower and Philippine-only, and below for academic buyers.

**Headline projections** (36 months, every run maxed; full model in FEASIBILITY.md):

| | Worst case (50-50) | Best case (80-20) |
|---|---|---|
| Revenue, 36 months | ₱49.14M | ₱49.14M |
| Net profit, year 1 | ₱1.33M | ₱1.52M |
| Net profit, year 2 | ₱2.39M | ₱3.03M |
| Net profit, year 3 | ₱7.33M | ₱9.28M |
| **Net profit, 36 months** | **₱11.05M** | **₱13.83M** |

Year 1 counts only AI and cloud costs (launch marketing, people and equipment funded separately); years 2–3 include marketing 15%, other operating 5%, staff 10%, equipment 5% and payment fees.

## 9. Success metrics

| Metric | Target |
|---|---|
| Direct customers | 1,127 by month 12; 4,217 by month 24; 15,779 by month 36 |
| Partners | 536 by month 12; 1,072 by month 24; 1,608 by month 36 |
| Research subscribers | 3 at launch (month 13); 16 by month 24; 30 by month 36 |
| Research consent rate | ≥ 60% of accounts |
| Trial → paid conversion | ≥ 25% (validate in the first 3 months) |
| Monthly churn | ≤ 2% |
| Share of documents reaching user review | < 5% |
| Parsing split | 80-20 or better by month 12 |
| AI cost as share of revenue | ≤ 31% (worst-case model, years 2–3) |

## 10. Release plan

| Milestone | Content |
|---|---|
| M0: build (12 weeks before month 1) | MVP scope; model test on 200 documents; CPA review of the engine; legal checklist |
| Month 1: launch | MVP live; free calculator; research consent collected; recruit first partners |
| Month 7: phase 2 | Directory, verification, reviews, boosts, lender and bank ads, community |
| Month 13: phase 3 | Research MCP server and the first quarterly industry report (12 months of history available) |
| Month 13+ | Growth phase (~11.6% monthly customer growth); native app with document scanner |

Calendar anchor (STRATEGY.md): soft launch around the Jan 25, 2027 Q4 2551Q deadline; main push for the Apr 15, 2027 annual return season.

## 11. Dependencies

Gemini API (Flash, Pro), Anthropic API (Haiku), Supabase, Netlify, PayMongo or Xendit, a partner CPA for engine review, a Philippine tax lawyer for the legal checklist and the research terms.

## 12. Risks

| Risk | Mitigation |
|---|---|
| Misread amounts reach a return | Per-field confidence, arithmetic checks, Haiku/Pro escalation, spot checks, user review, CPA-reviewed engine |
| AI cost overrun | Maxed-run pricing already modelled at worst case; daily spend cap; photo prep to move toward 80-20 |
| Research data re-identifies a business | Consent only; no locations; suppression under 20; indices, medians, rounding; query logging; contractual ban on re-identification |
| Too few consenting accounts per industry | Suppression keeps small industries hidden; research launches only after 12 months of data; sample size shown with every figure |
| Regulatory (Data Privacy Act, BIR) | No filing on users' behalf; consent per purpose; lawyer review; BIR ruling if scope changes |
| Slow acquisition | Free calculator, community and quarterly report for organic reach; partner channel; marketing 15% from year 2 |
| Year-1 funding | Year-1 model excludes launch costs; secure startup capital (FEASIBILITY.md section 7) |
| Competitors adopt pay-per-run | Partner network, tracker history and archive as switching costs |

## 13. Open questions

1. Prices VAT-inclusive or VAT added once Takatax is VAT-registered (year 2 in the model)?
2. Real trial conversion and churn: validate in the first quarter.
3. Real share of freelancers registered with the BIR (upside segment).
4. Boost uptake, ad fill and research subscriber demand: validate after each launch.
5. Whether to offer a paid detailed edition of the quarterly report later (still national, no locations).
