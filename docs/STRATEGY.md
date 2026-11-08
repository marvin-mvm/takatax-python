# Takatax: product and strategy

*Living plan, last updated November 2026. Figures marked "verify" need checking against a primary source before launch. Nothing here is legal advice; items in section 10 need a Philippine lawyer.*

## 1. What Takatax is

A pay-as-you-go tax platform for Filipino self-filers, freelancers and small businesses, and a free working platform for the bookkeepers and CPAs who serve them.

- **For taxpayers:** upload your COR, invoices, receipts and Form 2307s; get your 1701Q / 2551Q figures line by line, the SAWT schedule, and a tracker of your tax year.
- **For bookkeepers and CPAs:** a free platform to manage clients, meet new ones and get discounted filings.
- **What Takatax never does:** file returns, touch the BIR's software, or hold money between taxpayers and bookkeepers. Users (or their accredited bookkeepers) file themselves.

**Pay-as-you-go first.** Filipinos prefer paying per use, so everything is pay-as-you-go except one optional monthly plan, Premium (section 6), for businesses that upload and parse every month.

## 2. Tax logic: corrections to the original brief

| Brief said | Correct rule | Encoded in |
|---|---|---|
| Meals can be claimed under OSD but not 8% | Neither 8% nor OSD uses receipts. OSD is a flat 40% of gross (gross *income* for sellers of goods). Only itemized deductions use receipts. Client meals are "representation", capped at 1% of net revenue (services) or 0.5% of net sales (goods), RR 10-2002. Personal expenses are never deductible. | `rules/engine.py` `totals()`, `rules/validation.py` |
| "Your 2551Q / 1701Q is ready" for everyone | 8% filers don't file 2551Q; the 8% replaces percentage tax. VAT-registered taxpayers file 2550Q. | `_compute_2551q` |
| Quarterly = per quarter | 1701Q is cumulative (Jan 1 to quarter end). No Q4 1701Q: Q4 goes in the annual 1701/1701A (April 15). 2551Q is per quarter, all four quarters. | `run_quarter`, `Carryover` |
| Generate Alphalist .DAT | For payees, the attachment is the SAWT. The `.DAT` layout must come from the BIR's current Alphalist module, not guessed. | `sawt_rows()`, CSV export |
| Official Receipts | Since the EOPT Act (RA 11976, 2024) the invoice is the primary document; ORs are supplementary. | Extraction prompt |
| "Box 14A, Box 18" | Item numbers change between form versions; output uses the printed line labels. Add numbers only after checking the current form. | Form lines |
| COR sets the rules engine | The COR gives TIN, RDO, VAT status, tax types and line of business. The 8% election is often not on it; OSD vs itemized never is. User confirms. | `suggested_regime()` |

Also encoded: the 2023+ graduated table (2018–2022 kept for back years), percentage tax 1% from Jul 2020 to Jun 2023 and 3% after, the ₱250k reduction only for purely self-employed 8% filers, the ₱3M ceiling, and the 1701Q / 2551Q deadlines.

## 3. Segments

| Segment | Receipts matter? | Real pain |
|---|---|---|
| 8% freelancers (likely the majority; verify) | No | Tracking income, collecting 2307s, SAWT, cumulative math |
| Foreign-client freelancers (Upwork, Payoneer, Wise) | No | Income is in bank/e-wallet statements, not invoices; no 2307s |
| Graduated + OSD | No | The above plus percentage tax |
| Itemized: clinics, small businesses | Yes | Encoding hundreds of receipts; deductibility and caps |
| Bookkeepers and CPAs | Yes, for clients | Volume: many clients, same deadlines |

The upload accepts everything; the engine explains which documents count and why ("under the 8% option, none of these 45 receipts reduce your tax").

## 4. Accounts, trial and tracker

**One account per TIN.** Each account belongs to the taxpayer (their email/phone). Data, payments and history stay with that account. A TIN can't be split across accounts, and an account can't hold several TINs.

**The COR is required before any run.** It sets the profile and the trial key.

**Free trial:** one per TIN. COR + 10 documents with **full results**, effectively "your first quarter free". Why it's safe:
- AI cost per trial is about ₱1.
- The law allows one TIN per person, so for honest users one trial per TIN means one per taxpayer.
- A COR image *can* be edited and can't be checked against the BIR, but forging one for a ₱199 benefit isn't worth it (and is a crime).
- Emergency brake: a daily cap on trials across all users, plus spending limits and alerts on AI accounts.

**Tracker (free, always):** profile from the COR, deadline calendar and reminders, what was filed and paid this year, running income against the ₱3M limit. It's the reason to come back: Q2 only needs new documents because Q1 is stored, and the April annual return is built from the year's data.

**Privacy duties from storing data across quarters:** clear consent, a stated retention period, real account deletion, and database rules so each account only ever sees its own TIN. Extracted figures are kept even after the user deletes the photos.

**Document storage:** uploaded photos and PDFs are kept in the user's archive, organized by quarter and linked to each filing, searchable by date, supplier and amount, and shareable with their bookkeeper through access. A notice at upload says so: "Your photos will be kept in your archive (free up to 300 MB). You can delete them any time."
- **Free: 300 MB** (roughly 500–1,000 compressed receipt photos). When full, users delete old files to upload new ones; their extracted figures and filings stay.
- **More space:** pay-as-you-go storage or the Premium plan (section 6). Paid space is bought like prepaid load: 30 days, no auto-renewal, with a reminder before it ends.
- **If paid space lapses:** new uploads are locked; files stay viewable and downloadable for a grace period (e.g. 60 days) with several warnings; then only files above the free 300 MB are deleted.
- The value sold is organization (filings, search, bookkeeper access, records ready if the BIR asks), not raw space; general cloud storage is far cheaper per GB.

## 5. How documents are read

**Pay before any AI runs.** Every AI call checks on the server that the run is paid (or is the user's one trial). Free features (calculator, upload, file count) cost nothing to abuse.

| Tier | Reading | User sees |
|---|---|---|
| **Standard** | Gemini Flash reads every document and scores each field (amount, TIN, date, type). Unsure fields go to a stronger model automatically, at no extra charge. | Flagged fields only |
| **Premium** (+₱99 per filing, or included in the Premium monthly plan) | Double-checked: two independent models read every document; where they disagree, a stronger model reads it, and anything still unresolved is flagged. | More issues caught |
| **CPA-reviewed** (optional add-on) | A partner CPA reviews the result. | Human sign-off |

**User review screen** (all tiers): a scrollable card per doubtful document, with the photo, the fields read, and the unsure field highlighted; "Looks right" or "Fix it". What the user types replaces the AI's reading.

Model names never appear in the product or pricing; they change too often.

**Document limits:** every filing (Standard or Premium) and every month of Premium monthly includes **300 documents**; each additional document costs **₱2**. Files are counted for free at upload, so the price is shown before payment (e.g. "350 documents: 300 included + 50 × ₱2 = ₱100"). Files are capped at 10 MB each, with a hard maximum per run against abuse, two re-uploads per paid run, and hard spending caps on AI accounts.

**Estimated AI cost at the limit** (to re-check after model testing): Standard ≈ ₱0.10–0.20 per document (₱30–60 for 300). Premium double-check with a top model on every document ≈ ₱0.60–1.20 per document (₱180–360 for 300), which could exceed the ₱298 a Premium filing earns. So Premium's two independent readers are two **cheap** models, and only documents where they disagree go to a top model: ≈ ₱0.15–0.35 per document (₱45–105 for 300). The ₱2 extra-document price covers every tier. Most runs will be far below the limit (an 8% freelancer may have 10–40 documents a quarter).

**Choosing models:** test on 100–200 real, consented documents (faded thermal receipts, handwritten ORs, 2307s). Score exact matches on amounts, TINs, dates and type, and how often a model admits uncertainty when wrong. Pick the cheapest pair (reader + escalation) that clears ~98% on amounts and TINs. Candidates: Gemini Flash, a Groq-hosted vision model, Claude Haiku 5.5; escalation: Claude Sonnet 5.5 or Gemini Pro. Use paid API tiers only (free tiers may use inputs for training).

**Estimated AI cost per 50-photo run:** about ₱5–10 with a cheap reader plus escalation, versus ₱30–60 if everything went to a top model.

## 6. Pricing

| Who | Pays for | Price idea |
|---|---|---|
| Self-filer | Quarterly filing (1701Q + 2551Q) | ₱199, includes 300 documents |
| Self-filer | Additional documents (any tier) | ₱2 each beyond 300 |
| Self-filer | Annual return (1701A) | ₱499 |
| Self-filer | Premium (double-checked) / CPA-reviewed | +₱99 / +₱500–1,000 per filing |
| Self-filer | Extra storage (storage only, no reading) | ₱250 per 5 GB per month |
| Self-filer | **Premium monthly (the only monthly plan)** | **₱800/month: 15 GB storage + Premium reading of 300 documents** |
| Bookkeeper / CPA | Filings for clients | Discounted, e.g. ₱149–169 |
| Bookkeeper / CPA | Boost in search results | e.g. ₱99 per 7 days |
| Lenders, banks | Ads (section 9) | Per placement |

**Premium** is for businesses that upload and parse every month. It beats buying separately (3 × ₱250 storage + ₱199 filing = ₱949). Every upload that month gets Premium (double-checked) reading.
- Includes **300 documents a month**; each additional document is ₱2. Without a cap, a shop uploading 2,000 photos would cost ₱1,200–2,400 in AI, more than the plan earns.
- Paid month by month via GCash/Maya (renew when wanted) rather than auto-debit, so it still feels pay-as-you-go.

Money-back if documents can't be read. Payments via PayMongo or Xendit (GCash, Maya); compare fees.

## 7. Bookkeeper and CPA platform

Free to join and use, no subscription. They keep 100% of their own fees, paid directly by their clients.

- **Client access:** the client owns their account and taps "Give my bookkeeper access". The bookkeeper works inside each client's separate account, every action is logged, and the client can revoke access. No password sharing.
- **Verified badge:** shows exactly what was checked: BIR tax-agent accreditation number, PRC licence for CPAs, business registration, ID, and the date checked. Re-check on expiry. Competence is left to reviews.
- **Reviews:** only from clients linked to the bookkeeper who completed a filing. Bookkeepers can reply publicly. No tax figures in reviews.
- **Boosts (bookkeeper ads):** paid promotion of a bookkeeper's profile in search results, labelled "Sponsored"; only bookkeepers above a minimum rating (e.g. 4.0★) can buy them; organic ranking stays by rating, reviews and location (city / RDO).
- **Safety:** in-app chat with a report button; standing warnings never to share passwords; fast suspension of reported accounts.
- **Partner obligations:** business registration; BIR tax-agent accreditation if they file for clients for a fee (their legal duty, declared at sign-up); client consent required; client data stays in Takatax.
- **Cold start:** recruit bookkeepers first. Each brings existing clients, so the directory launches populated.

## 8. Community: anonymous questions, bookkeeper answers

A free public space where taxpayers ask for help and verified bookkeepers and CPAs answer. It brings search traffic, shows bookkeepers' expertise, and gives users a reason to return.

**Posting**
- Posters are **always anonymous** to everyone; Takatax knows which account posted, for moderation only.
- Posts **can be deleted but never edited**, so answers always match the question they were given for. Deleting a post removes its answers too; search engines may take a while to drop the page.
- TIN-like numbers, amounts, phone numbers, emails and names are **always blurred automatically** before a post goes live. No photo uploads in posts. The post box reminds users not to include personal details.
- **Visibility, chosen per post:** **public by default** (anyone can find it on Google) or **members-only** (visible only to logged-in users, never indexed). The setting is shown in the post box before posting.

**Answering**
- Only **verified bookkeepers and CPAs** can comment. The poster can reply in their own thread; other users can't.
- Answers must actually help; "message me" answers are removed. Daily comment limits per bookkeeper.
- **No paid or sponsored answers.** Answers are ranked by the poster's "This helped" mark and community helpfulness only.
- Each answer is labelled "From [name], verified bookkeeper. Not reviewed by Takatax."

**Chat**
- Anyone can open a bookkeeper's profile from an answer and **start a chat**.
- **Only users start chats**; bookkeepers can't message anyone first. **Users can't chat with other users.**
- **Messages can't be deleted** by either side, stated clearly before the first chat. They're kept for a defined period (e.g. 3–5 years, set with a lawyer) for safety and disputes, then deleted. After an account is deleted, its chats are kept only for that purpose, locked, and read by staff only when a problem is reported.
- **Tax documents go through "give my bookkeeper access"**, not chat attachments, so sensitive files stay in the client's account.

**Moderation:** report buttons on posts, answers and chats; fast suspension; published community rules.

## 9. Data, lenders and future features

**Income proof for users:** with a tap, a user shares a summary of their filed income with a lender, bank, landlord or embassy. Takatax charges nothing for this and doesn't take part in the lending; the user and lender deal directly. The summary states what it is: figures matching the documents and returns the user filed through Takatax (stronger when the BIR filing confirmation is attached). Not a legal document; a reliable cross-check. Confirm RA 9510 (Credit Information Corporation) and lender rules before formal lender partnerships.

**Trends and insights:** aggregated, anonymous trends: income by industry and region, 8% vs OSD choices, seasonality. Industry comes free from the COR's line of business (PSIC). Rules:
- separate opt-in consent for research use
- aggregates only; suppress any group under 10–20 people
- compare the same taxpayers over time and publish medians, so platform growth isn't mistaken for business growth
- publish methodology and sample size with every figure; position it as complementary to official data and offer it to BIR, DOF and PSA

**Future features (after the core is solid):**
- Bank and e-wallet statement import for freelancers paid by foreign clients
- Contextual ads from lenders and banks (by page context, not tax data; advertisers responsible for BSP/SEC ad rules)
- Simple business tools: inventory, procurement, invoicing

## 10. Ruled out for now

| Idea | Why not now |
|---|---|
| **Hosted Windows VM running eBIRForms with an AI agent** | Using eBIRForms commercially likely needs BIR approval under IP Code Sec. 176. Windows licensing for public users adds ~₱580 per user per month (Azure Virtual Desktop, external users; verify). Bookkeepers already have Windows. If ever revisited: a generic cloud PC, the user installs eBIRForms and presses Submit, time-based pricing, and a BIR ruling first. |
| **TSP certification (filing through Takatax)** | Requires registering as a provider and certifying each form's file format with the BIR (eTSPCert, RMO 8-2019, RMC 64-2021). Possible later; the bookkeeper model covers filing without it. |
| **Selling personal data** | Sensitive personal information; destroys user trust. Users share their own data, by choice. |

## 11. Legal checklist before launch

- Data Privacy Act: privacy notice, separate consents (processing, AI reading, research use, archive), chat retention notice, NPC registration check, processor agreements with AI and cloud providers, breach procedure.
- Disclaimer on every result: a computation tool, not tax advice. Never call the product a "tax advisor".
- Bookkeeper partner terms (accreditation, consent, no password sharing).
- Community and marketplace terms: anonymous posting, automatic blurring, public vs members-only posts, reviews, boosts labelled as sponsored, chat rules and retention, suspension.
- A Philippine tax lawyer to review the above, and a CPA to review `rules/engine.py` against 10 real filed returns.

## 12. Tech stack

- **Netlify:** the website, deployed from GitHub.
- **Supabase:** login, database, private file storage, backend functions, secrets (Singapore region).
- **AI APIs:** document reading only, called from Supabase functions, never the browser.
- **PayMongo or Xendit:** checkout; their webhook marks runs paid.

Plan: port the Python engine and tests in this repo to TypeScript for Supabase Edge Functions. Photos upload straight from the browser to private storage; each document is read by its own function call (avoids size and time limits) with live progress; results are readable only once the run is paid (enforced by database rules, not the browser).

## 13. Timing

| Date | Event | Play |
|---|---|---|
| Now | — | Launch the free 8% vs OSD calculator (no server, no AI cost) to collect interest |
| Jan 25, 2027 | Q4 2551Q | Soft launch with OSD/graduated filers; recruit the first bookkeepers |
| **Apr 15, 2027** | **Annual return season** | Main launch: annual 1701A, trial, tracker |
| May 15, 2027 | Q1 1701Q; 8% choice locked for the year | Convert calculator users |
| Aug 15 / Nov 15 | Q2 / Q3 1701Q | Retention through the tracker and reminders |

## 14. Next steps

1. Survey 50 target users and 10 bookkeepers: tax option, documents per quarter, how they're paid, what they pay today.
2. Collect 200 consented documents; build the model test; pick the reader and escalation models.
3. Port the engine to TypeScript; set up Supabase (schema, storage rules, paywall rules) and Netlify.
4. Build per-field confidence, escalation and the review screen.
5. CPA review of the engine; lawyer review of the legal checklist.
6. Choose a payment provider; replace the dev payment stub with checkout and a verified webhook.
