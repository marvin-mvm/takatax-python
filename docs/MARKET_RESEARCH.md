# Takatax: market sizing

*November 2026. Official counts are scarce for bookkeepers; every estimate and assumption is labelled. Re-check against PSA, DTI, BIR and PRC releases before using these numbers with investors.*

## Summary of the latest figures

| | Value | Section |
|---|---|---|
| Target market: operating micro businesses (sole-proprietor proxy) | 1,127,058 nationally; ~201,743 in NCR | 1 |
| Partners: 20% of accredited tax agents + CPAs at half that | 1,608 nationally; 288 in NCR | 2–4 |
| Customers at 0.1% / 1.5% | 1,127 / 16,906 nationally | 4, 7 |
| Full-year net profit at 0.1% (with partners, 35% operating costs, worst-case AI) | ≈ ₱910,000 nationally (≈ ₱1.44M at the 80-20 parsing split) | 8, 9 |
| Full-year net profit at 1.5% (same basis) | ≈ ₱11.25M nationally (≈ ₱14.68M at 80-20) | 8, 9 |
| 36-month plan: 0.1% by month 12, 1.4% by month 36 | 15,779 customers by month 36; ≈ ₱8.72M net over 36 months (direct customers only; year 1 counts only AI and cloud costs) | 10 |

Sections 5 and 7 show profit **before** operating costs; section 8 is the full profit and loss.

The combined model (direct customers on the 36-month path **plus** partners, boosts, lender/bank ads and paid research access, worst and best case, every run maxed) is in [FEASIBILITY.md](FEASIBILITY.md): ≈ ₱11.05M (worst) to ≈ ₱13.83M (best) net over 36 months.

## 1. Target: sole proprietors

The target is **sole proprietors**, measured by **operating micro enterprises** (PSA 2023 List of Establishments). Freelancers are left out: there is no official count, so they are treated as upside, not part of the plan.

| | Philippines | NCR | Basis |
|---|---|---|---|
| All establishments | 1,246,373 | 223,705 | PSA 2023 List of Establishments |
| MSMEs (99.6%) | 1,241,733 | — | PSA 2023 LE via BSP |
| **Micro enterprises (target)** | **1,127,058** | **~201,743** (est.) | National: PSA 2023 LE (90.4% of establishments). NCR: national × 17.9%, NCR's share of all establishments |

- **Active:** the List of Establishments counts operating businesses, so these are already active.
- **Sole proprietors vs micro:** most micro enterprises are sole proprietorships, but the LE doesn't split by legal form. Micro is the closest published proxy.
- **Upside not counted:** ~1.5M freelancers (SSS–DICT estimate, not official).

## 2. Partners: bookkeepers and CPAs

| | Philippines | NCR (est.) | Basis |
|---|---|---|---|
| BIR-accredited tax agents (used as the bookkeeper count) | 5,358 | ~959 | RNAB list, Feb 2022; no count of non-accredited bookkeepers exists |
| CPAs | ~200,000 | ~35,800 | ~191,977 in 2019; ~200,000 cited for 2023. Partner count is fixed at half the bookkeeper partners (section 3), not a share of this total |

NCR = national × 17.9% (no regional figures published).

## 3. Assumptions

**Direct customers**
- 0.1% of sole proprietors become customers.
- Split: 90% regular, 10% Premium; 50 of every 900 regular users buy 5 GB storage.
- Regular users run **12 times a year** at ₱199 (250 documents each).
- Premium: ₱800/month (300 documents a month). Storage: ₱250/month.

**Partners**
- Onboard **20% of bookkeepers** (accredited tax agents).
- **CPA partners fixed at half the bookkeeper partners** (most CPAs don't serve small businesses, so a share of all ~200,000 CPAs overstates them).
- Each partner runs **one client**, 12 times a year, at the partner price of **₱149 per run**. (Partners bring revenue only through their clients. Sensitivity at 3 clients below.)

**Costs (worst case)**
- Every run is full; half of documents are unsure (Flash → Haiku → Pro: ₱80 per 250-document run, ₱96 per 300). Section 9 shows the 80-20 split.
- Storage is full all year.
- Payment fees 2.5%; trials ~₱3.50 each; cloud and storage scale with accounts as described in section 8.
- Business tax: 3% percentage tax under ₱3M revenue; above it, VAT (12/112 of VAT-inclusive prices) minus input VAT on VAT-able purchases. Corporate income tax 20% for small corporations (taxable income up to ₱5M, assets up to ₱100M), 25% above.

**Per account per year** (AI, payment fees and the account's own storage)

| Account | Revenue | Cost | Profit |
|---|---|---|---|
| Regular, 12 runs | ₱2,388 | ₱1,024 | ₱1,364 |
| Premium | ₱9,600 | ₱1,630 | ₱7,970 |
| Storage add-on | ₱3,000 | ₱154 | ₱2,846 |
| Partner client, 12 runs at ₱149 | ₱1,788 | ₱1,009 | ₱779 |

## 4. Customers

| | Philippines | NCR |
|---|---|---|
| **Direct customers (0.1%)** | **1,127** | **202** |
| Regular (90%) | 1,014 | 182 |
| Premium (10%) | 113 | 20 |
| Regular users with storage add-on | 56 | 10 |
| **Partners** | **1,608** | **288** |
| Bookkeepers (20% of accredited tax agents) | 1,072 | 192 |
| CPAs (half the bookkeeper figure) | 536 | 96 |
| Partner clients (1 each) | 1,608 | 288 |

## 5. 12-month projection at 0.1%, before operating costs

| | PH: direct only | PH: direct + partners | NCR: direct only | NCR: direct + partners |
|---|---|---|---|---|
| Revenue | ₱3,674,232 | ₱6,549,336 | ₱656,616 | ₱1,171,560 |
| AI | ₱1,103,616 | ₱2,647,296 | ₱197,760 | ₱474,240 |
| AI, fees, trials, cloud and storage | ₱1,278,617 | ₱2,903,613 | ₱264,322 | ₱555,048 |
| **Profit before tax** | **₱2,395,615 (65%)** | **₱3,645,723 (56%)** | **₱392,294 (60%)** | **₱616,512 (53%)** |
| Business tax | VAT –₱257,096 | VAT –₱391,036 | 3% PT –₱19,698 | 3% PT –₱35,147 |
| Corporate income tax (20%) | –₱427,704 | –₱650,937 | –₱74,519 | –₱116,273 |
| **Net profit** | **≈ ₱1.71M** | **≈ ₱2.60M** | **≈ ₱298,000** | **≈ ₱465,000** |
| Net per month | ≈ ₱142,600 | ≈ ₱217,000 | ≈ ₱24,800 | ≈ ₱38,800 |

Each NCR column carries its own fixed hosting cost so it can stand alone. Excludes operating costs (marketing, staff, other operating, equipment), which section 8 adds.

**If each partner runs 3 clients:** Philippines ≈ ₱12.3M revenue, ≈ ₱3.97M net (25% corporate tax applies); NCR ≈ ₱2.20M revenue, ≈ ₱799,000 net.

## 6. Reading these numbers

1. **Partners add ~44% of revenue at one client each**, and ~70% at three. Each partner client is worth ~₱779 a year before operating costs, so clients per partner is the number to track.
2. **Margin drops with partners (65% → 56%)** because partner runs are discounted (₱149) while AI cost per run is the same.
3. **NCR stays under ₱3M**, so it pays 3% percentage tax; the national totals cross ₱3M and pay VAT.
4. **Freelancers are not included.** If even a small share are BIR-registered and adopt Takatax, it's added revenue.

## 7. Scenario: 1.5% of sole proprietors, before operating costs

Same assumptions as sections 3–5, with direct customers at **1.5%** instead of 0.1%. Partners unchanged (1,608 nationally, 288 in NCR).

| | Philippines | NCR |
|---|---|---|
| **Direct customers (1.5%)** | **16,906** | **3,026** |
| Regular (90%) | 15,215 | 2,723 |
| Premium (10%) | 1,691 | 303 |
| Regular users with storage add-on | 845 | 151 |

| | PH: direct only | PH: + partners (1 client) | NCR: direct only | NCR: + partners (1 client) |
|---|---|---|---|---|
| Revenue | ₱55,102,020 | ₱57,977,124 | ₱9,864,324 | ₱10,379,268 |
| AI | ₱16,554,432 | ₱18,098,112 | ₱2,963,136 | ₱3,239,616 |
| AI, fees, trials, cloud and storage | ₱18,556,845 | ₱20,176,341 | ₱3,329,580 | ₱3,620,110 |
| **Profit before tax** | **₱36,545,175 (66%)** | **₱37,800,783 (65%)** | **₱6,534,744 (66%)** | **₱6,759,158 (65%)** |
| VAT | –₱3,921,894 | –₱4,056,424 | –₱701,286 | –₱725,330 |
| Corporate income tax (25%) | –₱8,155,820 | –₱8,436,090 | –₱1,458,364 | –₱1,508,457 |
| **Net profit** | **≈ ₱24.47M** | **≈ ₱25.31M** | **≈ ₱4.38M** | **≈ ₱4.53M** |
| Net per month | ≈ ₱2.04M | ≈ ₱2.11M | ≈ ₱364,600 | ≈ ₱377,100 |

**At 3 clients per partner:** Philippines ≈ ₱63.7M revenue, ≈ ₱27.0M net; NCR ≈ ₱11.4M revenue, ≈ ₱4.83M net.

Reading it:
- At 1.5%, **direct customers carry the business**; partners add only ~5% of revenue at one client each.
- Taxable income is above ₱5M in every column, so **corporate income tax is 25%**, and all columns pay VAT.
- Operating costs (marketing, staff, other operating, equipment) are not included here; section 8 adds them.
- 1.5% is 15 times the base case. Treat it as a growth target, not a year-one plan (see the 36-month plan in section 10).

## 8. Full profit and loss: cloud scaling and operating costs

Takes sections 5 and 7 (partners at 1 client each, cloud and storage scaling with the customer base) and adds operating costs as a share of revenue: **marketing 15%, other operating 5%** (electricity, travel, subscriptions such as CRM, phone dialer, email), **staff 10%, equipment 5%** (35% in total). Still the worst case for AI (every run full, half of documents unsure).

**Cloud and storage on Takatax's side (monthly):**
- Under 5,000 accounts: Supabase Pro with small compute (~$40) + Netlify Pro ($19) + storage at $0.021/GB + downloads above the 250 GB included at $0.09/GB.
- 5,000+ accounts: Supabase Pro with a 2-core/8 GB database (~$135), point-in-time backups ($100), a parsing worker service (~$150, estimate), Netlify Pro ($19). Storage tiered: newest 20% on Supabase, older 80% on Backblaze B2 (~$0.006/GB) served through Cloudflare.
- Once stored files pass ~3 TB, tiering applies at any size.

| | PH 0.1% | NCR 0.1% | PH 1.5% | NCR 1.5% |
|---|---|---|---|---|
| Accounts (direct + partner clients) | 2,735 | 490 | 18,514 | 3,314 |
| Stored files | ~2.8 TB | ~0.5 TB | ~34.6 TB | ~6.2 TB |
| **Revenue** | **₱6,549,336** | **₱1,171,560** | **₱57,977,124** | **₱10,379,268** |
| AI | ₱2,647,296 | ₱474,240 | ₱18,098,112 | ₱3,239,616 |
| Payment fees + trials | ₱167,678 | ₱29,996 | ₱1,508,599 | ₱270,073 |
| Cloud + storage | ₱88,639 (~$117/mo) | ₱50,812 (~$67/mo) | ₱569,630 (~$753/mo) | ₱110,421 (~$146/mo) |
| **Gross profit** | **₱3,645,723 (56%)** | **₱616,512 (53%)** | **₱37,800,783 (65%)** | **₱6,759,158 (65%)** |
| Marketing (15%) | ₱982,400 | ₱175,734 | ₱8,696,569 | ₱1,556,890 |
| Other operating (5%) | ₱327,467 | ₱58,578 | ₱2,898,856 | ₱518,963 |
| Staff (10%) | ₱654,934 | ₱117,156 | ₱5,797,712 | ₱1,037,927 |
| Equipment (5%) | ₱327,467 | ₱58,578 | ₱2,898,856 | ₱518,963 |
| **Profit before tax** | **₱1,353,455 (21%)** | **₱206,466 (18%)** | **₱17,508,790 (30%)** | **₱3,126,415 (30%)** |
| Business tax | VAT –₱215,607 | 3% PT –₱35,147 | VAT –₱2,503,465 | VAT –₱447,314 |
| Corporate income tax | 20%: –₱227,570 | 20%: –₱34,264 | 25%: –₱3,751,331 | 20%: –₱535,820 |
| **Net profit** | **≈ ₱910,000 (13.9%)** | **≈ ₱137,000 (11.7%)** | **≈ ₱11.25M (19.4%)** | **≈ ₱2.14M (20.6%)** |
| Net per month | ≈ ₱75,900 | ≈ ₱11,400 | ≈ ₱937,800 | ≈ ₱178,600 |

VAT here is output VAT (12/112 of VAT-inclusive prices) minus input VAT on VAT-able purchases (AI and cloud services, payment fees, marketing, other operating costs, equipment); staff costs carry no VAT. Equipment is treated as a yearly expense rather than depreciated. Confirm both with a CPA.

**If AI costs half the worst case** (closer to typical usage: runs not always full, fewer unsure documents):

| | PH 0.1% | NCR 0.1% | PH 1.5% | NCR 1.5% |
|---|---|---|---|---|
| Net profit | ≈ ₱1.86M | ≈ ₱327,000 | ≈ ₱17.31M | ≈ ₱3.30M |
| Net per month | ≈ ₱154,600 | ≈ ₱27,200 | ≈ ₱1.44M | ≈ ₱275,000 |

Reading it:
- **Operating costs take 35% of revenue.** The business is profitable at every size, including the worst case at 0.1%.
- **AI cost is the swing factor.** In the worst case it's ~31–40% of revenue; halving it raises net profit by about 50% (at 1.5%) to 100–140% (at 0.1%). The photo-quality check and the 250/300-document caps are what keep it down.
- **Cloud and storage stay small**: about 1% of revenue nationally, even at ~35 TB of stored files (4% in the small NCR-only case, where the fixed hosting cost weighs more).
- **Marketing at 15% of revenue** is still the largest operating cost and the main lever for growing from 0.1% toward 1.5%.

## 9. Parsing split: 50-50 vs 80-20

Same as section 8 (operating costs 35%, partners at 1 client each, every run full). Only the share of documents Flash is unsure about changes. In both cases 40% of rechecked documents go on to Pro.

| | 50-50 | 80-20 |
|---|---|---|
| Documents Flash reads confidently | 50% | 80% |
| Rechecked by Haiku | 50% | 20% |
| Reach Pro | 20% | 8% |
| AI cost per document | ~₱0.32 | ~₱0.23 |
| Full 250-document run | ₱80 | ₱57 |
| Premium month (300 documents) | ₱96 | ₱69 |

| Net profit (12 months) | PH 0.1% | NCR 0.1% | PH 1.5% | NCR 1.5% |
|---|---|---|---|---|
| Revenue | ₱6,549,336 | ₱1,171,560 | ₱57,977,124 | ₱10,379,268 |
| AI, 50-50 | ₱2,647,296 (40%) | ₱474,240 (40%) | ₱18,098,112 (31%) | ₱3,239,616 (31%) |
| AI, 80-20 | ₱1,899,435 (29%) | ₱340,267 (29%) | ₱12,985,395 (22%) | ₱2,324,424 (22%) |
| **Net, 50-50** | **≈ ₱910,000 (13.9%)** | **≈ ₱137,000 (11.7%)** | **≈ ₱11.25M (19.4%)** | **≈ ₱2.14M (20.6%)** |
| **Net, 80-20** | **≈ ₱1.44M (22.1%)** | **≈ ₱244,000 (20.8%)** | **≈ ₱14.68M (25.3%)** | **≈ ₱2.80M (26.9%)** |
| Net per month, 50-50 | ≈ ₱75,900 | ≈ ₱11,400 | ≈ ₱937,800 | ≈ ₱178,600 |
| Net per month, 80-20 | ≈ ₱120,400 | ≈ ₱20,400 | ≈ ₱1.22M | ≈ ₱233,100 |

Moving from 50-50 to 80-20 adds ~₱534,000 (PH 0.1%) to ~₱3.42M (PH 1.5%) of net profit a year. Better photos (the upload quality check) are what move the split.

## 10. 36-month plan

Targets: **0.1% of sole proprietors by month 12** (1,127 customers; 202 in NCR) and **1.4% by month 36** (15,779; 2,824 in NCR). Direct customers only; partners are a separate target.

How the path is shaped:
- **Months 1–12:** a steady ~94 new customers a month while the product and marketing are being proven.
- **Months 13–36:** the customer base grows **~11.6% a month** (the constant rate that takes 1,127 to 15,779 in 24 months).
- **Churn:** customers who stop using Takatax must be replaced. At an assumed 2% a month, "sign-ups" is how many you actually need. Measure real churn and re-plan.

Monthly money, per customer: revenue ~₱272 (90% regular running monthly at ₱199, 10% Premium at ₱800, storage add-ons); AI ~₱82 (worst case, 50-50 split); ~2 GB stored.

**Expenses:**
- **Year 1 (months 1–12): AI and cloud only.** AI for customers and free trials (₱3.50 per sign-up) plus cloud and storage. No marketing, staff, other operating, equipment or payment-fee costs are counted, so year 1 shows the product's own running cost. Taxes still apply: 3% percentage tax on revenue (year 1 stays under ₱3M).
- **Years 2–3:** AI + payment fees (2.5%) + trials + cloud and storage (scaling as in section 8) + marketing 15% + other operating 5% + staff 10% + equipment 5% + VAT net of input VAT.
- Corporate income tax is shown per year below.

| Month | New (net) | Sign-ups (2% churn) | Total customers | NCR total | Revenue | Expenses | Profit before income tax |
|---|---|---|---|---|---|---|---|
| 1 | 94 | 94 | 94 | 17 | ₱25,530 | ₱12,601 | ₱12,929 |
| 2 | 94 | 96 | 188 | 34 | ₱51,061 | ₱21,295 | ₱29,766 |
| 3 | 94 | 98 | 282 | 50 | ₱76,591 | ₱29,989 | ₱46,602 |
| 4 | 94 | 100 | 376 | 67 | ₱102,122 | ₱38,683 | ₱63,438 |
| 5 | 94 | 101 | 470 | 84 | ₱127,652 | ₱47,377 | ₱80,275 |
| 6 | 94 | 103 | 564 | 101 | ₱153,182 | ₱56,071 | ₱97,111 |
| 7 | 93 | 105 | 657 | 118 | ₱178,441 | ₱64,673 | ₱113,768 |
| 8 | 94 | 107 | 751 | 134 | ₱203,972 | ₱73,367 | ₱130,604 |
| 9 | 94 | 109 | 845 | 151 | ₱229,502 | ₱82,061 | ₱147,441 |
| 10 | 94 | 111 | 939 | 168 | ₱255,032 | ₱90,755 | ₱164,277 |
| 11 | 94 | 113 | 1,033 | 185 | ₱280,563 | ₱99,449 | ₱181,113 |
| **12** | **94** | **115** | **1,127** | **202** | **₱306,093** | **₱108,144** | **₱197,950** |
| 13 | 131 | 154 | 1,258 | 225 | ₱341,673 | ₱253,083 | ₱88,590 |
| 14 | 146 | 171 | 1,404 | 251 | ₱381,326 | ₱282,230 | ₱99,096 |
| 15 | 163 | 191 | 1,567 | 280 | ₱425,597 | ₱312,635 | ₱112,962 |
| 16 | 183 | 214 | 1,750 | 313 | ₱475,300 | ₱348,920 | ₱126,380 |
| 17 | 203 | 238 | 1,953 | 350 | ₱530,435 | ₱389,170 | ₱141,265 |
| 18 | 227 | 266 | 2,180 | 390 | ₱592,088 | ₱434,179 | ₱157,909 |
| 19 | 253 | 297 | 2,433 | 436 | ₱660,803 | ₱484,343 | ₱176,460 |
| 20 | 283 | 332 | 2,716 | 486 | ₱737,666 | ₱540,456 | ₱197,210 |
| 21 | 316 | 370 | 3,032 | 543 | ₱823,491 | ₱603,111 | ₱220,380 |
| 22 | 352 | 413 | 3,384 | 606 | ₱919,094 | ₱672,905 | ₱246,190 |
| 23 | 394 | 461 | 3,778 | 676 | ₱1,026,105 | ₱751,026 | ₱275,079 |
| **24** | **439** | **515** | **4,217** | **755** | **₱1,145,337** | **₱838,069** | **₱307,268** |
| 25 | 490 | 575 | 4,707 | 843 | ₱1,278,421 | ₱935,225 | ₱343,196 |
| 26 | 547 | 641 | 5,254 | 940 | ₱1,426,986 | ₱1,058,982 | ₱368,005 |
| 27 | 611 | 716 | 5,865 | 1,050 | ₱1,592,934 | ₱1,179,504 | ₱413,430 |
| 28 | 682 | 799 | 6,547 | 1,172 | ₱1,778,165 | ₱1,314,105 | ₱464,060 |
| 29 | 761 | 892 | 7,308 | 1,308 | ₱1,984,853 | ₱1,464,371 | ₱520,482 |
| 30 | 849 | 996 | 8,157 | 1,460 | ₱2,215,441 | ₱1,632,014 | ₱583,427 |
| 31 | 948 | 1,111 | 9,105 | 1,630 | ₱2,472,918 | ₱1,819,205 | ₱653,713 |
| 32 | 1,059 | 1,240 | 10,164 | 1,819 | ₱2,760,542 | ₱2,028,314 | ₱732,228 |
| 33 | 1,181 | 1,385 | 11,345 | 2,031 | ₱3,081,302 | ₱2,261,513 | ₱819,789 |
| 34 | 1,319 | 1,546 | 12,664 | 2,267 | ₱3,439,542 | ₱2,521,962 | ₱917,581 |
| 35 | 1,472 | 1,725 | 14,136 | 2,530 | ₱3,839,338 | ₱2,812,621 | ₱1,026,716 |
| **36** | **1,643** | **1,926** | **15,779** | **2,824** | **₱4,285,576** | **₱3,137,046** | **₱1,148,530** |

| | Year 1 | Year 2 | Year 3 | 36 months |
|---|---|---|---|---|
| Net new customers | 1,127 | 3,090 | 11,562 | 15,779 |
| Sign-ups needed (2% churn) | 1,252 | 3,622 | 13,552 | 18,426 |
| Revenue | ₱1,989,742 | ₱8,058,915 | ₱30,156,020 | ₱40,204,676 |
| Expenses (incl. business tax) | ₱724,467 | ₱5,910,127 | ₱22,164,864 | ₱28,799,458 |
| Profit before income tax | ₱1,265,275 | ₱2,148,788 | ₱7,991,156 | ₱11,405,218 |
| Corporate income tax | 20%: –₱253,055 | 20%: –₱429,758 | 25%: –₱1,997,789 | –₱2,680,601 |
| **Net profit** | **₱1,012,220** | **₱1,719,030** | **₱5,993,367** | **₱8,724,617** |

Reading it:
- **Year 1 keeps ~64% of revenue as profit before income tax** because only AI and cloud are counted. In reality the payment provider still deducts its fee (~2.5%, about ₱50,000 over year 1), and launching needs marketing, people and equipment; those are funded outside this table (startup capital, the founder's own time, bookkeeper partners and free channels such as the calculator and the community).
- **From year 2 the full cost structure applies**, so the margin settles near the section 8 levels.
- **Marketing budget per new customer:** with marketing at 15% of revenue from month 13, it funds ~₱334 per new customer.
- **At the 80-20 parsing split** (section 9), AI drops from ~₱82 to ~₱59 per customer a month, adding ~₱23 of profit per customer per month (~₱360,000 a month by month 36).
- **Month 36:** ~1,930 sign-ups (about 64 a day) and ~₱1.15M profit before income tax that month.

## Sources

- 2023 List of Establishments, MSME counts: [BSP presentation](https://www.bsp.gov.ph/Inclusive%20Finance/EFLP/EFLP_MSMEs_01a.pdf), [DTI 2024 MSME statistics](https://www.dti.gov.ph/dti-knowledge-hub/dti-statistics/dti-msme-statistics), [DTI 2023 MSME Statistics in Brief](https://dtiwebfiles.s3.ap-southeast-1.amazonaws.com/MSME+Resources/2023+Philippine+MSME+Statistics+in+Brief_as+of+22+November+2024.pdf)
- Freelancer estimate (upside only): [Rappler](https://www.rappler.com/bulletin-board/sss-dict-expand-social-security-coverage-freelancers/), [The Chronicle](https://thechronicle.com.ph/sss-dict-partner-to-extend-social-security-coverage-to-1-5m-freelancers/)
- Accredited tax agents (5,358, Feb 2022): [Manila Times](https://digitaledition.manilatimes.net/article/281822877658259)
- CPAs: [AccountablePH](https://www.accountable.ph/are-your-accountants-and-your-bookkeepers-certified-ours-are-at-accountableph), [BPO AI](https://bpoai.ai/news/accounting-bpo-philippines), [PRC May 2025](https://www.prc.gov.ph/article/warm-congratulations-may-2025-licensure-examination-cpa-topnotchers), [PRC October 2025](https://prc.gov.ph/article/october-2025-licensure-examination-certified-public-accountants-results-released-five-5)
