# Takatax UI specification

*Version 1.0 · November 2026 · Status: approved direction for the MVP build. Companion documents: [BACKEND.md](BACKEND.md) (the APIs this UI calls), [PRD.md](PRD.md), [MVP_SPEC.md](MVP_SPEC.md).*

## 1. Stack

| Layer | Choice | Why |
|---|---|---|
| Runtime | **Node.js 20 LTS** | One JavaScript runtime for the UI and the backend functions |
| Framework | **Next.js (App Router), TypeScript, React** | Server-rendered pages for speed and SEO (calculator, community), client components for the upload flow |
| Styling | **Tailwind CSS** with the design tokens below as CSS variables | Tokens in one place; light and dark themes from the same classes |
| Components | **Radix UI primitives** (dialog, dropdown, tabs, toast, tooltip) styled with the tokens | Accessible behaviour (focus, keyboard, screen readers) without building it ourselves |
| Forms | React Hook Form + Zod | One schema shared with the backend for validation |
| Data | Supabase JS client for auth and realtime progress; the backend REST API for everything else | Live parsing progress without polling |
| Photo prep | `web/photo-prep/photo-prep.js` (already built), run in a Web Worker | Free, on-device: rotate, shrink, contrast, blur/dark/glare checks |
| Hosting | Netlify (Next.js runtime), deployed from GitHub | Preview deploy per pull request |

Pin exact versions in `package.json` and update deliberately.

## 2. Design direction

**Clean, professional, modern, friendly.** Users are sole proprietors and freelancers dealing with something they find stressful (the BIR). The interface should feel like a calm, competent friend: plain words, one task per screen, clear numbers, no clutter.

Principles:
1. **One job per screen.** Upload, review, pay, see results: never two at once.
2. **Numbers are the hero.** Peso amounts in a tabular figure face, aligned, never truncated.
3. **Say what happens, in plain words.** "We read 248 of 250. Please check 2." Not "Processing complete with exceptions."
4. **Calm by default; colour only for meaning.** Green for done, amber for "please check", red only for errors and amounts due.
5. **Mobile first.** Most users take receipt photos with a phone and file from it. Every screen works at 360 px wide; desktop is a wider version of the same layout.
6. **Taglish-friendly copy.** English UI with natural Filipino where it helps ("Salamat!" after payment, "Paki-check" on review cards). One voice everywhere.

## 3. Design tokens

### Colour

| Token | Light | Dark | Use |
|---|---|---|---|
| `--bg` | `#F6F8F7` | `#0E1412` | Page background |
| `--surface` | `#FFFFFF` | `#161E1B` | Cards, sheets |
| `--surface-2` | `#EEF3F1` | `#1E2824` | Inputs, subtle fills |
| `--text` | `#14201B` | `#E6EEEA` | Body text |
| `--text-muted` | `#5B6B64` | `#98A8A1` | Secondary text |
| `--border` | `#D9E2DE` | `#2A3732` | Dividers, input borders |
| `--brand` | `#0E7A5A` | `#4CC79A` | Primary actions, links, focus |
| `--brand-soft` | `#E1F2EB` | `#173328` | Selected states, success backgrounds |
| `--accent` | `#F2A93B` | `#F4B860` | Friendly highlights (badges, illustrations), used sparingly |
| `--warn` | `#9A5B00` | `#E9B055` | "Please check" text |
| `--warn-soft` | `#FDF1DC` | `#33270F` | "Please check" backgrounds |
| `--danger` | `#B3261E` | `#F2867E` | Errors, amounts due |
| `--danger-soft` | `#FBE7E5` | `#3A1C1A` | Error backgrounds |

Neutrals carry a slight green bias toward the brand. All text/background pairs meet **WCAG 2.2 AA** (4.5:1 for body text, 3:1 for large text and UI borders); check every new pair before use.

### Typography

| Role | Face | Size / line height | Weight |
|---|---|---|---|
| Display (page titles, big totals) | **Plus Jakarta Sans** | 28/34 mobile, 36/44 desktop | 700 |
| Heading | Plus Jakarta Sans | 20/28 | 600 |
| Body | Plus Jakarta Sans | 16/24 | 400 |
| Small / caption | Plus Jakarta Sans | 13/18 | 500 |
| Figures (amounts, TINs, dates in tables) | **IBM Plex Mono**, `tabular-nums` | 15/22 | 500 |

All from Google Fonts with system fallbacks (`system-ui, -apple-system, "Segoe UI", sans-serif`; `ui-monospace, Menlo, monospace`). Amounts always show the peso sign and two decimals: `₱12,450.00`.

### Space, shape, depth, motion

- **Spacing scale:** 4, 8, 12, 16, 24, 32, 48 px. Page gutter 16 px on phones, 24 px on tablets, content max width 1080 px.
- **Radius:** 10 px for inputs and buttons, 14 px for cards, 999 px for pills.
- **Shadow:** one soft level for cards (`0 1px 2px rgb(0 0 0 / .05), 0 4px 16px rgb(0 0 0 / .04)`); none in dark mode, borders instead.
- **Motion:** 150–220 ms ease-out for state changes; progress bars animate; nothing loops. Respect `prefers-reduced-motion`.
- **Icons:** Lucide (outline, 1.75 px stroke), 20 px default.

## 4. Components

| Component | Notes |
|---|---|
| Button | Primary (brand fill), secondary (outline), ghost, danger. 44 px min height for touch. Loading state keeps width. |
| Input, select, file drop | Label above, hint below, error replaces hint. TIN input formats as `123-456-789-000` while typing. |
| Card | Surface + border + radius 14; title row with optional action. |
| Amount | Tabular figures; negative and "amount due" in `--danger`. |
| Status pill | Done (brand-soft), Please check (warn-soft), Not counted (danger-soft), Processing (surface-2 with spinner). |
| Progress | Determinate bar with live count: "Reading 87 of 250". |
| Review card | Photo (tap to zoom), fields read, the unsure field highlighted in warn, buttons "Looks right" / "Fix it". |
| Return card | Form name and quarter, due date, line items as a ledger (label left, amount right), total row, amount to pay. |
| Payment sheet | Bottom sheet on mobile, dialog on desktop: what you're paying for, amount, GCash / Maya buttons. |
| Toast | Short confirmations: "Paid. Reading your documents now." |
| Empty state | One illustration, one sentence, one action. |
| Sponsored label | Small caps "Sponsored" on boosted listings and lender/bank ads; never on community answers. |
| Trend chart | Line chart for indices (base = 100) with sample size under each period; suppressed periods shown as gaps with a "fewer than 20 businesses" note. |

## 5. Screens and flows

Each screen serves one or more roles as defined in [PRD.md section 4](PRD.md#4-users-and-roles): visitor, account owner, partner, advertiser, research subscriber, staff. Navigation shows only what the signed-in role can use; a user with two roles (for example, a bookkeeper who also owns an account) switches with a role menu in the header.

### Public
1. **Home** — headline ("Your BIR figures, from your receipts. ₱199 per run."), the free 8% vs OSD calculator above the fold, how it works in three steps, pricing, bookkeeper directory link.
2. **Calculator** — inputs for gross, expenses, salary; three option cards with the lowest highlighted. No login.
3. **Bookkeeper directory** (phase 2) — search by city/RDO, verified badge, rating, "Sponsored" boosted profiles first.
4. **Community** (phase 2) — anonymous questions, verified answers; public posts are server-rendered for search engines.
4a. **Quarterly industry report** (phase 3) — free public page and PDF: top-growing and slowing industries, national only, no locations; methodology and sample sizes; link to research access.

### Sign-up and trial
5. **Sign up** — email or Google; phone OTP.
6. **Your COR** — upload BIR Form 2303; we show what we read (TIN, name, RDO, tax types) for confirmation; the user picks their income tax option if the COR doesn't show it. One account per TIN: a TIN already in use shows "This TIN already has an account. Log in or contact support."
6a. **Research consent** — one optional toggle after the COR step: "Include my figures in anonymous industry statistics (no names, no locations, groups of 20 or more only)." Off by default; changeable in settings.
7. **Free trial** — up to 10 documents read free, full results.

### Core loop
8. **Dashboard (tracker)** — next deadline card, this year's filed and paid, running income against the ₱3M limit, "Upload documents" primary action, storage used (e.g. "120 MB of 300 MB").
9. **Upload** — drag-drop or camera; photo prep runs as files are added; flagged photos listed with "Retake" / "Use anyway"; counter "212 documents · ₱199 (up to 250 included)"; extras priced live ("+ 12 × ₱2").
10. **Pay** — payment sheet; GCash/Maya via the payment provider; returns to a "Paid" state.
11. **Reading** — live progress per document; leaves the user free to close the page (we notify when done).
12. **Review** — only flagged documents, as review cards; "3 of 5 to check"; done when all are confirmed or fixed.
13. **Results** — return cards for each form the documents feed (1701Q, 2551Q, 0619-E, 1601-EQ), SAWT table, documents list (counted / check / not counted with reasons), download CSV.
14. **Archive** — documents by quarter; search by date, supplier, amount; delete to free space.

### Account
15. **Plan and billing** — runs bought, Premium status, storage add-ons (each a 30-day prepaid period with renewal reminders).
16. **Bookkeeper access** — grant or revoke a bookkeeper; activity log of what they did.
17. **Settings** — profile, tax option per year, notifications, data export, delete account.

### Bookkeeper portal (MVP: access only; phase 2: directory, boosts, community)
18. **Clients** — list of clients who granted access; open a client to work inside their account.
19. **Profile and verification** — accreditation number, PRC licence, business registration; badge status.
20. **Boosts** (phase 2) — buy 7-day boosts per city/RDO; available above the minimum rating.

### Research portal (phase 3, research subscribers)
21. **Plans** — academic ₱2,500/month, professional ₱9,900/month; checkout; renew monthly.
22. **API keys** — create (shown once), name, revoke; last-used time.
23. **Connect** — copy-paste setup for MCP clients (server URL, header), list of tools and metrics, example questions ("Which industries grew fastest last quarter?").
24. **Usage** — calls this month against the rate limit; query history.
25. **Methodology** — definitions, consent and suppression rules, method versions.

## 6. Content rules

- Use the user's words: "documents", "receipts", "your figures". Avoid "parse", "extraction", "OCR".
- Never say "tax advice". The footer on results: "Takatax computes figures from your documents. It isn't tax advice; check flagged items before filing."
- Errors say what happened and what to do: "This photo is too dark to read. Retake it in better light, or upload it anyway."
- Money in every button that charges: "Pay ₱199", "Pay ₱223 (₱199 + 12 extra documents)".

## 7. Accessibility and quality bar

- WCAG 2.2 AA; full keyboard use; visible focus ring (`--brand`, 2 px offset).
- Touch targets ≥ 44 px; form labels always visible.
- Works on a ₱6,000 Android phone over 4G: first load under 200 KB of JavaScript on public pages; images lazy-loaded.
- Light and dark themes follow the device; a manual toggle in settings.
- Tested at 360, 768 and 1280 px widths, in Chrome, Safari and Samsung Internet.
