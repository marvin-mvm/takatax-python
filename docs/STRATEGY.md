# Takatax: product and strategy

*Living plan, last updated November 2026. Figures marked "verify" need checking against a primary source before launch. Nothing here is legal advice; items in section 10 need a Philippine lawyer.*

## 1. What Takatax is

A pay-as-you-go tax platform for Filipino sole proprietors and other self-filers, and a free working platform for the bookkeepers and CPAs who serve them. The primary target is sole proprietors (operating micro businesses); freelancers are upside, since there's no official count of them. Market sizing and projections: [`MARKET_RESEARCH.md`](MARKET_RESEARCH.md).

- **For taxpayers:** upload your COR, invoices, receipts and Form 2307s; get every return's figures line by line (monthly 0619-E for withholding agents, quarterly 1601-EQ / 2551Q / 1701Q, and the annual return), the SAWT schedule, and a tracker of your tax year.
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
| **Sole proprietors (primary target; ~1.13M operating micro businesses)** | Depends on tax option | Monthly and quarterly forms, 2307s, receipts if itemized |
| Withholding agents (clinics, shops paying rent or contractors) | Yes | Monthly 0619-E and quarterly 1601-EQ on top of their own returns |
| 8% freelancers (upside; no official count) | No | Tracking income, collecting 2307s, SAWT, cumulative math |
| Foreign-client freelancers (Upwork, Payoneer, Wise) | No | Income is in bank/e-wallet statements, not invoices; no 2307s |
| Graduated + OSD | No | The above plus percentage tax |
| Itemized: clinics, small businesses | Yes | Encoding hundreds of receipts; deductibility and caps |
| Bookkeepers and CPAs | Yes, for clients | Volume: many clients, same deadlines |

The upload accepts everything; the engine explains which documents count and why ("under the 8% option, none of these 45 receipts reduce your tax").

## 4. Accounts, trial and tracker

**One account per TIN.** Each account belongs to the taxpayer (their email/phone). Data, payments and history stay with that account. A TIN can't be split across accounts, and an account can't hold several TINs.

**The COR is required before any run.** It sets the profile and the trial key.

**Free trial:** one per TIN. COR + 10 documents with **full results**, effectively "your first quarter free". Why it's safe:
- AI cost per trial is about ₱3.50 (worst case).
- The law allows one TIN per person, so for honest users one trial per TIN means one per taxpayer.
- A COR image *can* be edited and can't be checked against the BIR, but forging one for a ₱199 benefit isn't worth it (and is a crime).
- Emergency brake: a daily cap on trials across all users, plus spending limits and alerts on AI accounts.

**Tracker (free, always):** profile from the COR, deadline calendar and reminders, what was filed and paid this year, running income against the ₱3M limit. It's the reason to come back: Q2 only needs new documents because Q1 is stored, and the annual return is computed free from the year's stored data.

**Privacy duties from storing data across quarters:** clear consent, a stated retention period, real account deletion, and database rules so each account only ever sees its own TIN. Extracted figures are kept even after the user deletes the photos.

**Document storage:** uploaded photos and PDFs are kept in the user's archive, organized by quarter and linked to each filing, searchable by date, supplier and amount, and shareable with their bookkeeper through access. A notice at upload says so: "Your photos will be kept in your archive (free up to 300 MB). You can delete them any time."
- **Free: 300 MB** (roughly 500–1,000 compressed receipt photos). When full, users delete old files to upload new ones; their extracted figures and filings stay.
- **More space:** pay-as-you-go storage or the Premium plan (section 6). Paid space is bought like prepaid load: 30 days, no auto-renewal, with a reminder before it ends.
- **If paid space lapses:** new uploads are locked; files stay viewable and downloadable for a grace period (e.g. 60 days) with several warnings; then only files above the free 300 MB are deleted.
- The value sold is organization (filings, search, bookkeeper access, records ready if the BIR asks), not raw space; general cloud storage is far cheaper per GB.

## 5. How documents are read

**Pay before any AI runs.** Every AI call checks on the server that the run is paid (or is the user's one trial). Free features (calculator, upload, file count) cost nothing to abuse.

**One reading quality for everyone.** Every filing and every Premium month gets the same reader:

1. **Gemini Flash** reads every document and scores each tax-relevant field (amount, TIN, date, document type).
2. Documents with a **low-confidence field** are re-read by **Claude Haiku**. If both agree on every tax-relevant field, the reading is accepted (two models from different companies agreeing is strong evidence).
3. If they **disagree**, **Gemini Pro** (thinking set low) reads the document.
4. Anything **still unsure** after Pro goes to the user review screen.

This happens behind the scenes and isn't sold as a separate feature. Two safeguards catch confident-but-wrong reads, which no recheck sees: **arithmetic checks on every document** (VAT = 12/112 of the total, line items add up, 2307 withholding at a standard rate, date inside the period, TIN format), where any failure sends the document to step 2 regardless of confidence; and **random spot checks** of 2–5% of accepted documents to measure the quiet-error rate. Target: under 5% of documents reaching the user.

**CPA review** stays as an optional paid add-on (a partner CPA reviews the result).

**User review screen:** a scrollable card per doubtful document, with the photo, the fields read, and the unsure field highlighted; "Looks right" or "Fix it". What the user types replaces the AI's reading.

Model names never appear in the product or pricing; they change too often.

**Document limits:** every parse run includes **250 documents of any type** (receipts, invoices, received 2307s, withholding records), whenever the run happens: the limit is per run, not per month or quarter. Each month of Premium includes **300 documents**; each additional document costs **₱2**. Files are counted for free at upload, so the price is shown before payment (e.g. "300 documents: 250 included + 50 × ₱2 = ₱100"). Files are capped at 10 MB each, with a hard maximum per run against abuse, two re-uploads per paid run, and hard spending caps on AI accounts.

**Choosing settings:** test on 100–200 real, consented documents (faded thermal receipts, handwritten ORs, 2307s). Measure exact matches on amounts, TINs, dates and type; how often Flash admits uncertainty when it's wrong; how often Flash and Haiku agree on a wrong reading; what share of documents reach Haiku and Pro; and what share still reach the user. Tune the confidence threshold to keep user review under 5%. If Flash + Haiku alone meet that, drop the Pro step. Use paid API tiers only (free tiers may use inputs for training).

## 6. Pricing

| Who | Pays for | Price idea |
|---|---|---|
| Self-filer | Parse run (any time; every form its documents feed) | ₱199, up to 250 documents |
| Self-filer | Additional documents | ₱2 each beyond 250 |
| Self-filer | Annual return and all other forms | Free: computed from already-parsed documents |
| Self-filer | CPA review (optional) | +₱500–1,000 per review |
| Self-filer | Extra storage (storage only, no reading) | ₱250 per 5 GB per month |
| Self-filer | **Premium (the only monthly plan)** | **₱800/month: 15 GB storage + 300 documents read** |
| Bookkeeper / CPA | Parse runs for clients | Discounted: ₱149 per run (used in projections) |
| Bookkeeper / CPA | Boost in search results | e.g. ₱99 per 7 days |
| Lenders, banks | Contextual ads (section 9) | ~₱150 per 1,000 impressions (assumed in projections) |
| Research subscribers | Paid MCP access to industry trends (section 9), from month 13 | ₱2,500/month academic; ₱9,900/month professional |

**No parse, no fee.** Revenue comes only from parse runs, storage and Premium. Each document is parsed once, in the month it's uploaded; every form after that is math on stored data and costs nothing to produce, so it's free: 0619-E (withholding agents, months 1–2 of each quarter, due the 10th), 1601-EQ, 2551Q, 1701Q and the annual return. Users run whenever they like; each run is ₱199 regardless of size. Freelancers typically batch one run per quarter; withholding agents (clinics, shops paying rent or contractors) usually run monthly. Takatax shows the totals; documents a business issues itself (2307s to its suppliers, the QAP) stay the business's own work. 2307s a user receives are uploads and count toward the run's 250. Engine support for 0619-E and 1601-EQ still has to be built.

**Premium** is for businesses that upload and parse every month. It beats buying separately (3 × ₱250 storage + ₱199 parse run = ₱949). Reading quality is the same as every filing; Premium adds storage and a monthly document allowance.
- Includes **300 documents a month**; each additional document is ₱2. Without a cap, heavy uploaders could cost more in AI than the plan earns.
- Paid month by month via GCash/Maya (renew when wanted) rather than auto-debit, so it still feels pay-as-you-go.

Money-back if documents can't be read. Payments via PayMongo or Xendit (GCash, Maya); compare fees.

### Unit economics (November 2026 estimates; re-check after model testing)

Inputs: Gemini 3 Flash $0.50 / $3 per million tokens (input / output); Claude Haiku 5.5 $0.10 / $0.50; Gemini 3.1 Pro $2 / $12; ~1,120 tokens per photo on Gemini; ₱63 per $1; GCash fee ~2.5%. Assumed per document: ~800 instruction tokens; ~600 output tokens on Flash and Haiku; ~1,000 on Pro with thinking set low (thinking is billed as output).

| Cost per document | |
|---|---|
| Flash | ~₱0.17 |
| Haiku | ~₱0.05 |
| Pro, thinking low | ~₱0.62 |
| **Blended, typical** (10% re-read by Haiku, 4% reach Pro) | **~₱0.20** |
| **Blended, 80-20** (20% re-read by Haiku, 8% reach Pro) | **~₱0.23** |
| **Blended, worst case 50-50** (50% re-read by Haiku, 20% reach Pro) | **~₱0.32** |

| Product (worst case unless stated) | Revenue after fee | Cost | Profit | Margin |
|---|---|---|---|---|
| ₱199 parse run, typical 40 documents (typical case) | ₱194 | ₱8 | ₱186 | 96% |
| ₱199 parse run, at the 250 limit | ₱194 | ₱80 | ₱114 | 59% |
| ₱800 Premium, 300 documents + 15 GB | ₱780 | ₱116 | ₱664 | 85% |
| Extra document (₱2) | ₱1.95 | ₱0.32 | ₱1.63 | 84% |
| Extra storage, 5 GB (₱250) | ₱244 | ₱7 | ₱237 | 97% |
| Free trial (COR + 10 documents) | — | ~₱3.50 | — | customer acquisition |
| Free 300 MB per user | — | ~₱0.40/month | — | 10,000 full users ≈ ₱4,000/month |

**Product documents:** [`PRD.md`](PRD.md), [`MVP_SPEC.md`](MVP_SPEC.md), [`FEASIBILITY.md`](FEASIBILITY.md), [`UI_SPEC.md`](UI_SPEC.md), [`BACKEND.md`](BACKEND.md). Users and roles are defined in PRD.md section 4. The feasibility study's combined model (direct customers, partners, boosts, ads and paid research access; every run maxed) gives ≈ ₱11.05M (worst, 50-50) to ≈ ₱13.83M (best, 80-20) net over 36 months.

**Projections:** see [`MARKET_RESEARCH.md`](MARKET_RESEARCH.md) for market size, the partner channel, the full profit and loss with operating costs (marketing 15%, other operating 5%, staff 10%, equipment 5%), the 50-50 vs 80-20 parsing split and the 36-month plan. Headline: at 0.1% of sole proprietors plus partners, ≈ ₱910,000 net a year in the worst case (≈ ₱1.44M at 80-20); at 1.5%, ≈ ₱11.25M (≈ ₱14.68M at 80-20); the 36-month plan reaches 15,779 customers and ≈ ₱8.72M cumulative net (year 1 counts only AI and cloud costs; launch marketing, people and equipment in year 1 are funded separately). Takatax itself moves from 3% percentage tax to **VAT once revenue passes ₱3M**; decide whether prices are VAT-inclusive (assumed in the projections) or VAT is added on top once registered.

**Photo prep before upload (built: `web/photo-prep/`):** rotates phone photos upright, shrinks them to 2,000 px, applies a gentle contrast boost and flags blurry, dark or glary photos for a retake, all in the browser at no cost. It lowers the share of documents needing re-reads, which moves the parsing split toward 80-20. Auto-crop and straightening come later with a native app (Android ML Kit Document Scanner, iOS VisionKit).

Fixed: Supabase Pro ~$25/month (~₱1,575, includes 100 GB storage), covered by about 9 parse runs a month; cloud and storage scale with accounts as described in MARKET_RESEARCH.md section 8 (~$117/month at ~2,700 accounts, ~$753/month at ~18,500). Biggest uncertainty: how many thinking tokens Pro uses, and what share of documents need it. Both are measured in the model test.

**Storage provider:** stay on Supabase Storage. It shares login and access rules with the database (each account sees only its own TIN's files) and has a Singapore region. Alternatives are cheaper per GB (Cloudflare R2 ~$0.015 with free downloads; Backblaze B2 ~$0.006) but save only pesos at this scale (~₱800/month even at 1 TB). Revisit when stored files reach several terabytes: move older archived files to R2 or B2 (both S3-compatible). Check region options for Data Privacy Act cross-border notices.

## 7. Bookkeeper and CPA platform

Free to join and use, no subscription. They keep 100% of their own fees, paid directly by their clients.

- **Client access:** the client owns their account and taps "Give my bookkeeper access". The bookkeeper works inside each client's separate account, every action is logged, and the client can revoke access. No password sharing.
- **Verified badge:** shows exactly what was checked: BIR tax-agent accreditation number, PRC licence for CPAs, business registration, ID, and the date checked. Re-check on expiry. Competence is left to reviews.
- **Reviews:** only from clients linked to the bookkeeper who completed a filing. Bookkeepers can reply publicly. No tax figures in reviews.
- **Boosts (bookkeeper ads):** paid promotion of a bookkeeper's profile in search results, labelled "Sponsored"; only bookkeepers above a minimum rating (e.g. 4.0★) can buy them; organic ranking stays by rating, reviews and location (city / RDO).
- **Safety:** in-app chat with a report button; standing warnings never to share passwords; fast suspension of reported accounts.
- **Partner obligations:** business registration; BIR tax-agent accreditation if they file for clients for a fee (their legal duty, declared at sign-up); client consent required; client data stays in Takatax.
- **Cold start:** recruit bookkeepers first. Each brings existing clients, so the directory launches populated.
- **Targets used in projections:** 20% of BIR-accredited tax agents (~1,072 of 5,358) plus CPAs at half that (~536): ~1,608 partners nationally, ~288 in NCR.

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

**Research access (third income stream, from month 13):** researchers pay for monthly and quarterly industry trends for Philippine micro businesses through a Takatax MCP server, instead of waiting two years for the PSA's preliminary annual figures. Industry comes free from the COR's line of business (PSIC). Rules:
- separate opt-in consent for research use, collected from launch so 12 months of history exist by month 13
- aggregates only, national by industry: **no locations**, no individual records, no exact amounts
- suppress any group under 20 businesses; indices, medians and shares, rounded
- compare the same businesses over time and publish medians, so platform growth isn't mistaken for business growth
- methodology and sample size with every figure; subscriber terms forbid re-identification; every query logged
- pricing: ₱2,500/month academic, ₱9,900/month professional (below Statista Starter at ~₱12,500)

**Future stream (not modelled):** a premium monthly newsletter anyone can subscribe to, Takatax user or not, with the same monthly industry details in a fixed, general format. The MCP server stays the granular option for advanced users, possibly moving to pay-as-you-go pricing.

**Quarterly industry report (free):** a general report each quarter (top-growing and slowing industries, national only, no locations) for press, partners and credibility; it also markets the paid research access. Position it as complementary to official data and offer it to BIR, DOF and PSA.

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
- Takatax's own taxes: 3% percentage tax while gross sales stay under ₱3M; VAT registration (12%) once over, including VAT on foreign digital services (AI APIs) since 2024. Set up with a CPA.
- Disclaimer on every result: a computation tool, not tax advice. Never call the product a "tax advisor".
- Bookkeeper partner terms (accreditation, consent, no password sharing).
- Community and marketplace terms: anonymous posting, automatic blurring, public vs members-only posts, reviews, boosts labelled as sponsored, chat rules and retention, suspension.
- A Philippine tax lawyer to review the above, and a CPA to review `rules/engine.py` against 10 real filed returns.

## 12. Tech stack

- **Netlify:** the Next.js website (Node.js 20) and backend functions, deployed from GitHub. See [`UI_SPEC.md`](UI_SPEC.md) and [`BACKEND.md`](BACKEND.md).
- **Supabase:** login, database, private file storage, realtime progress (Singapore region).
- **AI APIs:** document reading only, called from backend functions, never the browser.
- **PayMongo or Xendit:** checkout; their webhook marks runs paid.

- **Photo prep:** runs in the user's browser before upload (`web/photo-prep/`, built and tested).

Plan: port the Python engine and tests in this repo to TypeScript; run the backend as Node.js functions on Netlify (not Supabase Edge Functions), so the whole codebase shares one runtime. Photos upload straight from the browser to private storage; documents are read by background functions in batches from a job queue (avoids size and time limits) with live progress; results are readable only once the run is paid (enforced by database rules, not the browser).

## 13. Timing

| Date | Event | Play |
|---|---|---|
| Now | — | Launch the free 8% vs OSD calculator (no server, no AI cost) to collect interest |
| Jan 25, 2027 | Q4 2551Q | Soft launch with OSD/graduated filers; recruit the first bookkeepers |
| **Apr 15, 2027** | **Annual return season** | Main launch: trial, parse runs, free annual return from the tracker |
| May 15, 2027 | Q1 1701Q; 8% choice locked for the year | Convert calculator users |
| Aug 15 / Nov 15 | Q2 / Q3 1701Q | Retention through the tracker and reminders |

## 14. Next steps

Done: tax rules engine prototype (Python, tested), receipt-reading prototype (single Claude model), UI preview, photo prep (`web/photo-prep/`), market sizing and projections.

1. Survey 50 sole proprietors and 10 bookkeepers: tax option, documents per month, how they file today, what they pay, likely churn.
2. Collect 200 consented documents; build the model test (Flash → Haiku → Pro); measure the real parsing split and tune photo-prep thresholds.
3. Port the engine to TypeScript; set up Supabase (schema, storage rules, paywall rules) and Netlify; wire photo prep into the upload.
4. Build per-field confidence, the arithmetic checks, escalation and the review screen; add 0619-E and 1601-EQ to the engine.
5. CPA review of the engine; lawyer review of the legal checklist.
6. Choose a payment provider; replace the dev payment stub with checkout and a verified webhook.
7. Plan year-1 funding: the 36-month plan counts only AI and cloud costs in year 1, so launch marketing, people, equipment and payment fees (~₱50,000) need separate money.
