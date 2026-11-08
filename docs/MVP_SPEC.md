# Takatax — MVP specification

*Version 1.0 · November 2026 · Implements PRD.md section 5 (MVP column). UI in [UI_SPEC.md](UI_SPEC.md); services and data in [BACKEND.md](BACKEND.md); numbers in [FEASIBILITY.md](FEASIBILITY.md).*

Users and roles (account owner, direct customer, partner, partner client, and so on) are as defined in [PRD.md section 4](PRD.md#4-users-and-roles).

## 1. MVP goal

Prove, with paying users, that Takatax reads Philippine tax documents accurately enough and cheaply enough to sell at ₱199 per run of up to 250 documents, even when every run is maxed out.

**Exit criteria (by month 6):**
- ≥ 560 paying direct customers (on the 36-month path) and ≥ 260 partners.
- ≥ 98% exact match on amounts and TINs for accepted documents; < 5% of documents reaching user review.
- AI cost per document ≤ ₱0.32 (worst case) and trending toward ₱0.23 (80-20).
- Zero results shown for unpaid runs (paywall audit).

## 2. In scope

1. **Accounts:** sign-up (email/Google + phone OTP); COR upload read by Flash, confirmed by the user; one account per TIN; tax option per year.
2. **Free trial:** 10 documents once per TIN, full results; daily global cap.
3. **Upload:** photos and PDFs, max 10 MB; browser photo prep (`web/photo-prep/`) with retake prompts; counter and live price.
4. **Runs and payment:** ₱199 per run (250 documents), ₱149 for partner-run client runs, ₱2 per extra document; GCash/Maya via PayMongo or Xendit; verified webhooks; refund for unreadable runs.
5. **Reading pipeline:** Flash → Haiku recheck → Pro on disagreement; arithmetic checks; spot checks; spend guard.
6. **Review screen:** flagged fields only; confirm or fix.
7. **Returns:** 1701Q (cumulative), 2551Q, 0619-E, 1601-EQ, annual return, SAWT CSV; excluded documents with reasons.
8. **Tracker:** deadlines, filed and paid this year, ₱3M threshold; email reminders (SMS in phase 2).
9. **Archive and plans:** 300 MB free; storage add-on ₱250/5 GB/30 days; Premium ₱800/month (15 GB, 300 documents); lapse grace period.
10. **Bookkeeper access:** owner grants/revokes; partner client list; audit log.
11. **Public:** home page with the free 8% vs OSD calculator.
12. **Research consent:** the optional opt-in at sign-up and in settings, stored with a consent version. No research outputs yet; collecting consent from month 1 gives 12 months of history for phase 3.

## 3. Out of scope for the MVP

Directory and badges, reviews, boosts, lender and bank ads, community and chat, income-summary sharing (all phase 2, month 7); research MCP server, research portal and quarterly report (phase 3, month 13); native apps and auto-crop; bank/e-wallet statement import; VAT-registered taxpayers' 2550Q; filing with the BIR.

## 4. Acceptance criteria

| Feature | Acceptance criteria |
|---|---|
| COR onboarding | Given a clear COR photo, TIN, name and RDO are read correctly in ≥ 95% of test CORs; a duplicate TIN is refused with a clear message. |
| Trial | A TIN can run one trial; a second attempt is refused; trials stop for the day when the global cap is hit. |
| Photo prep | Phone photos are uploaded at ≤ 2,000 px long edge; blurry/dark/glary test photos are flagged; a 250-photo batch prepares without freezing a mid-range Android phone. |
| Pricing | 212 documents show ₱199; 262 documents show ₱223 (₱199 + 12 × ₱2); a partner-run client run shows ₱149. |
| Paywall | No model call is made for an unpaid run (verified in logs); `GET /returns` returns nothing for an unpaid run. |
| Reading | On the 200-document test set: ≥ 98% exact match on amounts and TINs for accepted documents; < 5% reach review; every escalation logged with its model path and cost. |
| Worst-case cost | A maxed 250-document run where half the documents need a recheck costs ≤ ₱80 in AI (≤ ₱96 for a 300-document Premium month). |
| Review | Only flagged fields are editable; a correction recomputes returns within 10 seconds. |
| Returns | Engine outputs match the Python prototype's 31 golden tests and a CPA's check of 10 real filed returns. |
| Storage | Uploads block at quota with a clear message; deleting a photo frees space and keeps its figures; a lapsed add-on locks uploads and starts the 60-day grace period. |
| Partner access | A partner sees only accounts that granted access; revoking access removes it immediately; every partner action is in the audit log. |

## 5. Limits and guardrails

| Limit | Value |
|---|---|
| Documents per run | 250 (₱199 / ₱149); 300 per Premium month |
| Extra documents | ₱2 each |
| File size | 10 MB |
| Trial | 10 documents, once per TIN; global daily cap (start: 300 trials/day) |
| Re-uploads per paid run | 2 |
| AI spend | Daily cap with automatic queue pause and alert |
| Rate limits | Sign-up, OTP and uploads per IP and per account |

## 6. Model test (before launch)

200 consented real documents: invoices issued, supplier receipts (faded thermal, handwritten ORs, crumpled), Form 2307s, CORs. For each model path measure: exact-match rate on amounts, TINs, dates and type; confident-but-wrong rate; share sent to Haiku and Pro; share reaching review; cost per document. Ship only if the targets in section 4 hold. Tune photo-prep thresholds on the same set.

## 7. Build plan (12 weeks)

| Weeks | Work |
|---|---|
| 1–2 | Next.js app shell, design tokens, auth, accounts, COR onboarding; Supabase schema and RLS |
| 3–4 | Upload with photo prep, signed uploads, runs and pricing, checkout and webhooks |
| 5–7 | Reading pipeline (Flash, Haiku, Pro, arithmetic checks, queue, spend guard); model test |
| 6–8 | Engine port to TypeScript with golden tests; 0619-E, 1601-EQ, annual |
| 8–9 | Review screen, results, SAWT export, tracker and reminders |
| 9–10 | Archive, storage add-on, Premium, lapse handling; bookkeeper access |
| 11 | Security review, privacy consents, paywall audit, load test at deadline volume |
| 12 | CPA review fixes, beta with 20 users and 3 bookkeepers, launch checklist |

## 8. Launch checklist

- [ ] Model test passed (section 6)
- [ ] CPA sign-off on the engine against 10 real returns
- [ ] Lawyer review: privacy notice, consents, terms, partner terms
- [ ] NPC registration check done; processor agreements with AI and cloud providers
- [ ] Payment provider live; webhook signatures verified; refund flow tested
- [ ] Spend caps set at every AI provider and in the spend guard
- [ ] Paywall audit passed
- [ ] Takatax registered (SEC, BIR) and invoicing set up; VAT plan for when revenue passes ₱3M
