# Takatax backend documentation

*Version 1.0 · November 2026 · Audience: engineers building the MVP. Companion documents: [UI_SPEC.md](UI_SPEC.md), [PRD.md](PRD.md), [MVP_SPEC.md](MVP_SPEC.md). The Python code in this repository is the prototype the TypeScript services port from.*

## 1. Architecture

```
Browser (Next.js UI, photo prep in a Web Worker)
   │  HTTPS (JWT from Supabase Auth)
   ▼
Netlify
   ├── Next.js server routes  /api/v1/*          (Node.js 20, TypeScript)
   ├── Background functions   parse-batch        (Node.js 20, up to 15 min each)
   └── Scheduled functions    storage-lifecycle, reminders, spend-guard
   │
   ▼
Supabase (Singapore region)
   ├── Postgres  (data, row-level security, job queue table)
   ├── Auth      (email, Google, phone OTP)
   ├── Storage   (private buckets: uploads, archive)
   └── Realtime  (parsing progress to the browser)
   │
   ├──► Gemini API (Flash, Pro) ─┐  document reading only,
   ├──► Anthropic API (Haiku)  ──┘  called from background functions
   ├──► PayMongo or Xendit (GCash, Maya checkout + signed webhooks)
   └──► Backblaze B2 via Cloudflare (older archive files, once storage passes ~3 TB)
```

**Runtime:** everything Takatax runs is **Node.js 20 LTS with TypeScript**. Supabase Edge Functions (Deno) are not used, so the whole codebase shares one runtime, one test runner and one set of libraries.

**Repository layout (target):**

```
apps/web/            Next.js app: UI + /api/v1 routes
packages/engine/     tax rules engine (port of takatax/rules, pure functions)
packages/reader/     reading pipeline: prompts, schemas, model clients, checks
packages/db/         SQL migrations, generated types, RLS policies
netlify/functions/   background and scheduled functions
web/photo-prep/      browser photo prep (built)
```

## 2. Services

| Service | Responsibility |
|---|---|
| **API** (`/api/v1`) | Auth-checked REST endpoints for accounts, uploads, runs, results, billing, bookkeeper access. Validates input with Zod schemas shared with the UI. |
| **Reader** (`parse-batch`) | Reads documents with Flash → Haiku → Pro, runs arithmetic checks, writes fields and confidence. Processes a batch of up to 25 documents per invocation, in parallel. |
| **Engine** | Computes returns (1701Q, 2551Q, 0619-E, 1601-EQ, annual) from parsed documents. Pure functions; no I/O. |
| **Billing** | Creates checkouts, verifies payment webhooks, unlocks runs, manages Premium and storage periods. |
| **Scheduler** | Storage lifecycle (grace periods, tiering), deadline reminders, AI spend guard, trial cap reset. |

## 3. Data model

All tables have `id uuid primary key`, `created_at`, `updated_at`. Money is stored as integer centavos (`bigint`). Sensitive columns are noted.

| Table | Key columns | Notes |
|---|---|---|
| `accounts` | `owner_user_id`, `tin` (unique, sensitive), `registered_name`, `rdo_code`, `vat_registered`, `business_type`, `trial_used` | **One account per TIN.** Created from the COR. |
| `tax_options` | `account_id`, `year`, `regime` (`8_percent` / `graduated_osd` / `graduated_itemized`), `mixed_income` | One row per account per year. |
| `documents` | `account_id`, `storage_path`, `bytes`, `doc_type`, `doc_date`, `status` (`uploaded` / `reading` / `accepted` / `needs_review` / `rejected`), `reasons[]`, `reader_path` (e.g. `flash`, `flash+haiku`, `flash+haiku+pro`), `run_id` | Photo deleted from storage if the user deletes it; fields stay. |
| `document_fields` | `document_id`, `field` (`amount`, `vat`, `tin_issuer`, `tin_recipient`, `date`, `doc_number`, `atc`, `income_payment`, `tax_withheld`, `category`), `value`, `confidence`, `source_model`, `user_corrected` | Per-field confidence drives escalation and review. |
| `runs` | `account_id`, `kind` (`trial` / `regular` / `partner` / `premium_month`), `included_docs` (10 / 250 / 300), `extra_docs`, `price_centavos`, `status` (`awaiting_payment` / `paid` / `reading` / `review` / `complete`) | A run is the unit of payment. |
| `payments` | `account_id`, `run_id` or `plan_period_id`, `provider`, `provider_ref` (unique), `amount_centavos`, `status`, `raw_webhook` | Idempotent on `provider_ref`. |
| `plan_periods` | `account_id`, `kind` (`premium` / `storage_5gb`), `starts_at`, `ends_at`, `docs_included`, `docs_used`, `bytes_included` | 30-day prepaid periods; no auto-renewal. |
| `returns` | `account_id`, `form` (`1701Q` / `2551Q` / `0619E` / `1601EQ` / `annual`), `year`, `period`, `lines jsonb`, `amount_payable_centavos`, `warnings[]`, `engine_version` | Recomputed free whenever documents change. |
| `partners` | `user_id`, `kind` (`bookkeeper` / `cpa`), `bir_accreditation_no`, `prc_license_no`, `business_tin`, `verified_at`, `rating` | Verification checked by staff. |
| `partner_access` | `account_id`, `partner_id`, `granted_at`, `revoked_at` | Granted and revoked only by the account owner. |
| `boosts` | `partner_id`, `area` (city/RDO), `starts_at`, `ends_at`, `payment_id` | 7 days each; only partners at or above the minimum rating. |
| `ad_campaigns` | `advertiser` (lender/bank), `placement`, `starts_at`, `ends_at`, `cpm_centavos`, `budget_centavos` | Contextual only: never targeted by tax data. |
| `ad_impressions_daily` | `campaign_id`, `date`, `impressions`, `clicks` | Aggregated daily; no per-user tracking. |
| `community_posts`, `answers` | `author_account_id` (hidden), `body` (blurred), `visibility` (`public` / `members`), `deleted_at` | Phase 2. Posts deletable, never editable. |
| `chats`, `messages` | `user_id`, `partner_id`, `body`, `retain_until` | Phase 2. Only users start chats; no deletion; retention period applies. |
| `audit_log` | `actor_user_id`, `account_id`, `action`, `details jsonb` | Every partner action and every admin read. |
| `job_queue` | `run_id`, `document_id`, `stage`, `attempts`, `locked_until`, `last_error` | Postgres-backed queue for the reader. |
| `ai_spend_daily` | `date`, `provider`, `model`, `tokens_in`, `tokens_out`, `cost_centavos` | Feeds the spend guard and the unit-economics dashboard. |

## 4. Security and privacy

- **Row-level security on every table.** A user reads an account's rows only if they own it or hold active `partner_access`. Example policy for `documents`:

  ```sql
  create policy read_own_or_granted on documents for select using (
    exists (select 1 from accounts a where a.id = documents.account_id and a.owner_user_id = auth.uid())
    or exists (select 1 from partner_access pa join partners p on p.id = pa.partner_id
               where pa.account_id = documents.account_id and pa.revoked_at is null and p.user_id = auth.uid())
  );
  ```
- **Paywall in the database.** `returns` rows are readable only when the run that produced them is `complete` and paid (or is the account's trial). The UI never decides this.
- **Uploads:** the API issues short-lived signed upload URLs to the private `uploads` bucket; files go browser → storage directly. Max 10 MB per file; images and PDFs only.
- **AI calls happen only in background functions**, only for paid runs or the one trial, and never from the browser. API keys live in Netlify environment variables.
- **Spend guard:** a scheduled function sums `ai_spend_daily`; above the daily cap it pauses the queue and alerts. Provider-side hard limits are set too.
- **Data Privacy Act:** TINs, returns and income are sensitive personal information. Encrypt at rest (Supabase default) and in transit; keep only what's needed; consent screens for AI reading, archive storage, research use and chat retention; delete-my-account removes data except legally retained chat records; breach procedure documented.
- **Rate limits:** sign-up, OTP, uploads and trial creation per IP and per account; daily global trial cap.
- **Webhooks:** verify the provider signature, then process idempotently on `provider_ref`.

## 5. API

Base path `/api/v1`. JSON in and out. Auth via the Supabase session JWT (`Authorization: Bearer`). Errors: `{ "error": { "code": "...", "message": "..." } }` with plain-language messages.

| Method and path | Purpose |
|---|---|
| `POST /accounts` | Create the account from a COR upload (`storage_path`); returns what was read for confirmation. Rejects a TIN that already has an account. |
| `PATCH /accounts/{id}` | Confirm profile, set tax option for a year. |
| `POST /uploads` | Request signed upload URLs for N files (with byte sizes); returns URLs and pending `document` ids. |
| `POST /runs` | Create a run for uploaded documents. Response includes the price: base (₱199 / ₱149 partner) + ₱2 × documents beyond the included count. Trial runs (10 documents) are free once per TIN. |
| `POST /runs/{id}/checkout` | Create a GCash/Maya checkout; returns the provider URL. |
| `POST /webhooks/payments` | Provider webhook: marks the payment and run paid, enqueues reading jobs. |
| `GET /runs/{id}` | Run status and per-document progress (also pushed via Realtime). |
| `GET /runs/{id}/review` | Documents needing the user's check, with fields and confidence. |
| `POST /documents/{id}/confirm` | User confirms or corrects fields (`user_corrected = true`). Triggers recomputation. |
| `GET /returns?year=&form=` | Computed returns for the account (paywall enforced by RLS). |
| `GET /returns/{id}/sawt.csv` | SAWT schedule as CSV. |
| `GET /archive?query=` | Search documents by date, supplier, amount. |
| `DELETE /documents/{id}/file` | Delete the stored photo; keep extracted fields. |
| `POST /plans` | Buy a Premium month or a 5 GB storage month (returns a checkout). |
| `POST /partner-access` / `DELETE /partner-access/{id}` | Account owner grants or revokes a bookkeeper. |
| `GET /partners/me/clients` | Bookkeeper's client list. |
| `POST /partners/me/boosts` | Buy a 7-day boost for an area (phase 2). |
| `GET /calculator?gross=&expenses=&salary=&year=` | Public 8% vs OSD vs itemized comparison; no auth, no AI. |

## 6. Reading pipeline

Triggered when a run is paid. One `job_queue` row per document; `parse-batch` claims up to 25 rows (`for update skip locked`), processes them in parallel, and re-invokes itself until the run's queue is empty.

1. **Prepare:** the photo was already rotated, shrunk and quality-checked in the browser. The worker loads it from storage.
2. **Flash** (Gemini Flash, JSON schema output) reads the document and returns fields with a confidence per field.
3. **Arithmetic checks** (plain code): VAT = 12/112 of total; line items add up; 2307 withholding at a standard rate (1, 2, 5, 10, 15%); date inside the period; TIN format; duplicates (issuer TIN + number). A failure marks the document unsure regardless of confidence.
4. **Haiku recheck** (Claude Haiku, same schema) for unsure documents. If both agree on every tax-relevant field, accept.
5. **Pro** (Gemini Pro, thinking low) for documents Flash and Haiku disagree on.
6. **Still unsure** → `needs_review`; the user sees a review card.
7. **Spot checks:** 2–5% of accepted documents are re-read by Haiku in the background to measure the quiet-error rate.
8. **Compute:** when every document in the run is accepted or confirmed, the engine recomputes the account's returns.

Retries: provider 429/5xx errors back off exponentially (max 5 attempts); a refusal or unreadable result goes straight to `needs_review`. Every call is logged to `ai_spend_daily`.

**Cost per document (November 2026 prices):** Flash ~₱0.17, Haiku ~₱0.05, Pro (thinking low) ~₱0.62. Blended: ~₱0.32 when half of documents need a recheck (worst case), ~₱0.23 at 80-20 (best case). A maxed 250-document run costs ₱79.75 / ₱57.40; a maxed 300-document Premium month ₱95.70 / ₱68.88.

## 7. Tax engine

A TypeScript port of `takatax/rules` (rates, validation, engine, optimizer) as pure functions. The 31 Python tests become golden test cases: same inputs, same peso outputs, run in CI. Additions for the MVP: 0619-E and 1601-EQ for withholding agents, and the annual return from stored quarters. Every computed return records `engine_version` so past results can be reproduced.

## 8. Storage lifecycle

- Free 300 MB per account; Premium 15 GB; storage add-on 5 GB per 30-day period.
- At 100% of quota, uploads are blocked with a clear message; deleting photos frees space; extracted fields stay.
- When a paid period lapses: uploads locked, files viewable and downloadable for 60 days with reminders at 30, 14 and 3 days, then files above 300 MB are deleted (oldest first).
- Once total storage passes ~3 TB, files older than 90 days move to Backblaze B2 (served through Cloudflare); newest files stay on Supabase.

## 9. Operations

| Area | Plan |
|---|---|
| Environments | `dev` (local Supabase), `staging` (Netlify preview + staging project), `prod` |
| CI/CD | GitHub Actions: typecheck, lint, unit tests (engine goldens, reader checks), migration check; Netlify deploys on merge |
| Monitoring | Error tracking, uptime checks on `/api/v1/health`, queue depth, AI spend, payment webhook failures |
| Backups | Supabase daily backups; point-in-time recovery from 5,000 accounts |
| Load | Deadline peaks (10th, 15th, 25th of the month): pre-scale the database, raise worker concurrency, queue absorbs bursts |

## 10. Cloud cost by scale

| Accounts | Monthly cloud and storage (estimate) |
|---|---|
| Under 5,000 | Supabase Pro + small compute (~$40), Netlify Pro ($19), storage $0.021/GB: **~$67–117** |
| ~17,400 (month 36 plan) | Supabase Pro + 2-core/8 GB database (~$135), backups ($100), worker headroom (~$150), Netlify ($19), tiered storage: **~$750** |

Full cost and revenue modelling: [FEASIBILITY.md](FEASIBILITY.md).
