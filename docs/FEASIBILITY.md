# Takatax — Feasibility study

| | |
|---|---|
| Version | 1.1 |
| Date | November 2026 |
| Model | [`tools/financial_model.py`](../tools/financial_model.py) — run `python3 tools/financial_model.py out.json` to reproduce every figure |
| Basis | Every parse run maxed out (250 documents per run, 300 per Premium month); worst case 50-50 and best case 80-20 parsing splits; 900 : 100 direct-customer split with 50 storage add-ons per 900 regular customers |
| Terms | Users and roles as defined in [PRD.md section 4](PRD.md#4-users-and-roles) |
| Related | [PRD.md](PRD.md) · [MVP_SPEC.md](MVP_SPEC.md) · [MARKET_RESEARCH.md](MARKET_RESEARCH.md) · [STRATEGY.md](STRATEGY.md) |

## 1. Summary

**Verdict: feasible.** Takatax is profitable in every year of the 36-month plan in both the worst and best cases, even with every run maxed out. The main conditions are reading accuracy (proved by the pre-launch model test), keeping AI cost per document at or below ₱0.32, and funding year-1 launch costs outside the operating model.

| | Worst case (50-50) | Best case (80-20) |
|---|---|---|
| AI cost per document | ₱0.32 | ₱0.23 |
| AI per maxed ₱199 run (250 docs) | ₱79.75 | ₱57.40 |
| AI per maxed Premium month (300 docs) | ₱95.70 | ₱68.88 |
| Revenue, 36 months | ₱49,135,106 | ₱49,135,106 |
| Net profit, year 1 | ₱1,326,909 | ₱1,523,796 |
| Net profit, year 2 | ₱2,389,777 | ₱3,033,789 |
| Net profit, year 3 | ₱7,328,367 | ₱9,276,946 |
| **Net profit, 36 months** | **₱11,045,053** | **₱13,834,531** |
| Month 36 profit before income tax | ₱1,338,145 | ₱1,693,282 |

| Feasibility area | Rating | Basis |
|---|---|---|
| Market | Feasible | 1.13M operating micro businesses; plan needs 1.4% by month 36. Research demand backed by a two-year lag in official micro-business statistics |
| Technical | Feasible | Tax engine prototype tested (31 tests); photo prep built and tested (7 tests); reading pipeline uses available models at known prices; MCP is an open standard |
| Legal and regulatory | Feasible with conditions | No filing on users' behalf; Data Privacy Act compliance; research only on consented, aggregated data; lawyer review before launch |
| Operational | Feasible | Small team; cloud, storage and MCP hosting stay ~1–2.5% of revenue |
| Financial | Feasible | Positive profit every month in both cases; worst-case lowest month ₱15,828 profit before income tax |

## 2. Market feasibility

### Taxpayers and partners

| Data point | Value | Source |
|---|---|---|
| Operating micro enterprises (target proxy for sole proprietors) | 1,127,058 nationally | PSA 2023 List of Establishments (via BSP, DTI) |
| NCR share of establishments | 17.9% (223,705 of 1,246,373) → ~201,743 micro in NCR | DTI 2023 MSME Statistics in Brief |
| BIR-accredited tax agents | 5,358 | RNAB list, Feb 2022 (Manila Times) |
| Registered CPAs | ~200,000 | AccountablePH (2019: 191,977); ~200,000 cited for 2023 |
| Freelancers (upside, not modelled) | ~1.5M | SSS–DICT working estimate, Oct 2026 |

Targets: 0.1% of micro businesses by month 12 (1,127 direct customers), 1.4% by month 36 (15,779). Partners: 20% of accredited tax agents (1,072) plus CPAs at half that (536) = 1,608 by month 36, ramping evenly from month 1. Sign-ups needed over 36 months: 18,426 at 2% monthly churn (21,069 at 4%).

### Research subscribers

| Data point | Value | Source |
|---|---|---|
| Official annual business survey (ASPBI) | Preliminary results **two years** after the reference year; final after three | PSA statistical activities schedule |
| Official quarterly business survey (QSPBI) | ~30 days after the quarter, but covers **leading industry major groups**, not micro businesses | PSA schedule; PSA 2024 QSPBI clearance |
| International benchmark price | Statista Starter ≈ $199 (≈ ₱12,500) per user per month, billed annually | Statista plan pages |

Takatax can publish micro-business trends by industry each month, about 20 days after month end, against a two-year wait for official preliminary data. Buyers: universities and think tanks, bank and lender research units, consultancies, investors, local governments and media. The model assumes 3 subscribers at launch (month 13) rising to 30 by month 36, half academic (₱2,500) and half professional (₱9,900).

## 3. Technical feasibility

| Component | Status | Evidence |
|---|---|---|
| Tax rules engine | Prototype built | `takatax/rules`, 31 passing tests |
| Photo prep | Built | `web/photo-prep`, 7 passing tests; browser check flagged blurry, dark and glare photos |
| Reading | Prototype (single Claude model); production pipeline specified | BACKEND.md section 7 |
| Research MCP server | Specified | BACKEND.md section 8; aggregates computed from consented accounts only |
| Stack | Specified | Next.js on Node.js 20, Supabase, Netlify (UI_SPEC.md, BACKEND.md) |

**AI cost per document** (November 2026 prices; ₱63 per $1):

| Model | Price per million tokens (input / output) | Cost per document |
|---|---|---|
| Gemini 3 Flash | $0.50 / $3.00 | ~₱0.17 |
| Claude Haiku 5.5 | $0.10 / $0.50 | ~₱0.05 |
| Gemini 3.1 Pro (thinking low) | $2.00 / $12.00 | ~₱0.62 |

| Parsing split | Rechecked by Haiku | Reach Pro | Blended per document | Maxed run (250) | Maxed Premium month (300) |
|---|---|---|---|---|---|
| **Worst case 50-50** | 50% | 20% | ₱0.32 | ₱79.75 | ₱95.70 |
| **Best case 80-20** | 20% | 8% | ₱0.23 | ₱57.40 | ₱68.88 |

Research queries use precomputed aggregates, not AI, so their running cost is hosting only (~$20 a month).

## 4. Legal and regulatory feasibility

| Topic | Position |
|---|---|
| Filing with the BIR | Not done by Takatax. Users or their accredited bookkeepers file. No TSP certification needed. |
| Tax advice | Takatax is a computation tool; disclaimers on every result. |
| Data Privacy Act (RA 10173) | TINs and tax returns are sensitive personal information: consent per purpose, encryption, row-level security, audit log, deletion, breach procedure, NPC registration check. |
| Research data | Separate opt-in consent; aggregates only; no locations; groups under 20 suppressed; indices, medians and shares, rounded; re-identification banned in subscriber terms; queries logged. Lawyer review of the research terms before phase 3. |
| Partners filing for clients | Their obligation to hold BIR tax-agent accreditation (RR 11-2006 as amended). |
| Ads | Contextual only; labelled "Sponsored"; advertisers responsible for BSP/SEC financial-ad rules. |
| Takatax's own taxes | 3% percentage tax under ₱3M revenue (year 1); VAT from year 2; corporate income tax 20% up to ₱5M taxable income, 25% above. |

## 5. Operational feasibility

- **Team (from year 2, funded by the 10% staff line):** founder/product, one full-stack engineer, one operations and partner-success person; a partner CPA on retainer; from phase 3, the founder or a part-time analyst owns the quarterly report and research methodology.
- **Cloud and storage:** ~$67–117 a month under 5,000 accounts; ~$770 a month at ~17,400 accounts (month 36), including tiered storage of ~35 TB and MCP hosting.
- **Peaks:** deadline days (10th, 15th, 25th) handled by the job queue and pre-scaling.

## 6. Financial feasibility

### Assumptions

| Assumption | Value | Basis |
|---|---|---|
| Direct-customer path | 1,127 by month 12; 11.6% monthly growth to 15,779 by month 36 | 0.1% / 1.4% targets |
| Direct-customer split | 90% regular, 10% Premium; 50 storage add-ons per 900 regular | Business decision (900 : 100, 50) |
| Usage | **Every run maxed:** regular customers run monthly (250 documents); Premium uses 300 documents every month; partner clients run monthly (250) | Worst-case usage |
| Prices | ₱199 run; ₱149 partner run; ₱800 Premium; ₱250 storage add-on | PRD.md section 8 |
| Partners | Even ramp to 1,608 by month 36, one partner client each | MARKET_RESEARCH.md section 2 |
| Boosts | ₱99 per 7 days (≈ ₱429 a month continuous); 15% of partners boosting; from month 7 | Assumption; validate after launch |
| Lender and bank ads | 12 ad views per account per month, 60% sold, ₱150 per 1,000 (~$2.4 CPM); from month 7 | Between the Philippine Meta median (~$1.3) and global finance CPMs ($6–30) |
| Research subscriptions | 3 subscribers in month 13 rising evenly to 30 in month 36; average ₱6,200 per month; ~$20/month hosting | Priced below Statista Starter (~₱12,500); assumption to validate |
| Churn | 2% a month (affects sign-ups needed and trial cost) | Assumption; validate |
| Year-1 costs | **AI and cloud only** | Business decision; launch costs funded separately |
| Years 2–3 costs | AI, cloud and hosting, payment fees 2.5% (ads excluded), marketing 15%, other operating 5%, staff 10%, equipment 5% | Business decision |
| Taxes | Year 1: 3% percentage tax. Years 2–3: VAT (12/112 of VAT-inclusive prices, less input VAT on VAT-able costs). Corporate income tax 20% / 25% | NIRC as amended (CREATE) |

### Revenue by stream (same in both cases)

| Revenue stream | Year 1 | Year 2 | Year 3 | 36 months | Share |
|---|---|---|---|---|---|
| Regular parse runs (₱199) | ₱1,312,087 | ₱5,314,255 | ₱19,885,652 | ₱26,511,994 | 54.0% |
| Premium (₱800/month) | ₱586,080 | ₱2,373,760 | ₱8,882,480 | ₱11,842,320 | 24.1% |
| Storage add-ons (₱250/month) | ₱91,575 | ₱370,900 | ₱1,387,888 | ₱1,850,362 | 3.8% |
| Partner client runs (₱149) | ₱519,116 | ₱1,477,484 | ₱2,435,852 | ₱4,432,452 | 9.0% |
| Bookkeeper and CPA boosts | ₱163,835 | ₱638,095 | ₱1,051,994 | ₱1,853,924 | 3.8% |
| Lender and bank ads | ₱8,530 | ₱42,755 | ₱137,569 | ₱188,854 | 0.4% |
| Research subscriptions (MCP) | ₱0 | ₱703,565 | ₱1,751,635 | ₱2,455,200 | 5.0% |
| **Total** | **₱2,681,223** | **₱10,920,814** | **₱35,533,070** | **₱49,135,106** | 100% |

**Future stream (not in these figures):** a premium monthly newsletter anyone can subscribe to, Takatax user or not, with the same monthly industry details in a fixed, general format. The MCP server stays the granular option for advanced users, possibly moving to pay-as-you-go pricing. It would add revenue on top of this plan.

Three income streams beyond parsing: **boosts** (~₱1.85M), **research subscriptions** (~₱2.46M over two years of operation) and **lender and bank ads** (~₱189,000). Together ~9.2% of revenue. Ads are small at Philippine rates and better treated as a partnership channel.

### Profit and loss, worst case (50-50)

| | Year 1 | Year 2 | Year 3 | 36 months |
|---|---|---|---|---|
| **Revenue** | **₱2,681,223** | **₱10,920,814** | **₱35,533,070** | **₱49,135,106** |
| AI (maxed parsing) | –₱878,172 | –₱3,217,178 | –₱10,383,122 | –₱14,478,472 |
| Cloud, storage and MCP hosting | –₱63,978 | –₱132,662 | –₱458,394 | –₱655,034 |
| Payment fees | ₱0 | –₱271,951 | –₱884,888 | –₱1,156,839 |
| Marketing (15%) | ₱0 | –₱1,638,122 | –₱5,329,960 | –₱6,968,083 |
| Other operating (5%) | ₱0 | –₱546,041 | –₱1,776,653 | –₱2,322,694 |
| Staff (10%) | ₱0 | –₱1,092,081 | –₱3,553,307 | –₱4,645,388 |
| Equipment (5%) | ₱0 | –₱546,041 | –₱1,776,653 | –₱2,322,694 |
| Business tax | 3% PT: –₱80,437 | VAT: –₱489,516 | VAT: –₱1,598,936 | –₱2,168,889 |
| Profit before income tax | ₱1,658,636 | ₱2,987,221 | ₱9,771,156 | ₱14,417,014 |
| Corporate income tax | 20%: –₱331,727 | 20%: –₱597,444 | 25%: –₱2,442,789 | –₱3,371,961 |
| **Net profit** | **₱1,326,909** | **₱2,389,777** | **₱7,328,367** | **₱11,045,053** |
| Net margin | 49.5% | 21.9% | 20.6% | 22.5% |

### Profit and loss, best case (80-20)

| | Year 1 | Year 2 | Year 3 | 36 months |
|---|---|---|---|---|
| **Revenue** | **₱2,681,223** | **₱10,920,814** | **₱35,533,070** | **₱49,135,106** |
| AI (maxed parsing) | –₱632,064 | –₱2,315,561 | –₱7,473,244 | –₱10,420,869 |
| Cloud, storage and MCP hosting | –₱63,978 | –₱132,662 | –₱458,394 | –₱655,034 |
| Payment fees | ₱0 | –₱271,951 | –₱884,888 | –₱1,156,839 |
| Marketing (15%) | ₱0 | –₱1,638,122 | –₱5,329,960 | –₱6,968,083 |
| Other operating (5%) | ₱0 | –₱546,041 | –₱1,776,653 | –₱2,322,694 |
| Staff (10%) | ₱0 | –₱1,092,081 | –₱3,553,307 | –₱4,645,388 |
| Equipment (5%) | ₱0 | –₱546,041 | –₱1,776,653 | –₱2,322,694 |
| Business tax | 3% PT: –₱80,437 | VAT: –₱586,118 | VAT: –₱1,910,708 | –₱2,577,263 |
| Profit before income tax | ₱1,904,745 | ₱3,792,236 | ₱12,369,262 | ₱18,066,242 |
| Corporate income tax | 20%: –₱380,949 | 20%: –₱758,447 | 25%: –₱3,092,315 | –₱4,231,712 |
| **Net profit** | **₱1,523,796** | **₱3,033,789** | **₱9,276,946** | **₱13,834,531** |
| Net margin | 56.8% | 27.8% | 26.1% | 28.2% |

### Sensitivity (36-month net profit)

| Scenario | Worst case | Best case |
|---|---|---|
| Base | ₱11.05M | ₱13.83M |
| Year 1 also carries full operating costs (35%) and payment fees | ₱10.24M (year 1: ₱0.52M) | ₱13.03M (year 1: ₱0.72M) |
| No research subscribers | ₱10.02M | ₱12.81M |
| No secondary or third income (no boosts, ads or research) | ₱9.12M | ₱11.91M |
| Half the boost uptake (7.5% of partners) | ₱10.63M | ₱13.42M |
| Direct customers at half the plan | ₱6.58M | ₱8.21M |
| Churn 4% instead of 2% | ₱11.04M (sign-ups needed 21,069 vs 18,426) | — |

Takatax stays profitable in every scenario tested. The largest sensitivity is customer acquisition, not AI cost.

## 7. Funding

The model counts only AI and cloud in year 1. Launch needs separate money for:
- marketing to reach ~104 sign-ups a month (at the year-2 rate of ~₱334 per new customer: ~₱420,000 for year 1),
- people and equipment for the 12-week build and first year,
- payment fees (~₱67,000 on year-1 revenue),
- legal (including research terms), CPA review, registration.

If year 1 carried the full 35% operating costs plus fees, it would still net ~₱0.52M (worst) to ~₱0.72M (best). Real early costs will be higher than percentages of small revenue, hence startup capital.

## 8. Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Accuracy below target | Medium | High | Model test gate; escalation; arithmetic checks; review screen; CPA-reviewed engine |
| Acquisition slower than plan | Medium | High | Calculator, community and quarterly report for organic reach; partner channel; at half the customers the plan still nets ₱6.58M (worst) |
| Research data re-identifies a business | Low | High | Consent only; no locations; suppression under 20; rounding; query logs; contractual ban |
| Research demand below plan | Medium | Low | Research is 5% of revenue; without it the plan nets ₱10.02M (worst) |
| AI prices rise | Low | Medium | Worst case already priced; model per step can change; daily spend cap |
| Regulatory change (BIR, NPC) | Low | Medium | No filing on users' behalf; lawyer review; BIR ruling if scope expands |
| Data breach | Low | High | RLS, encryption, audit log, least privilege, breach procedure |
| Partner adoption below 1,608 | Medium | Low | Partner client runs are 9% of revenue |

## 9. Recommendation

Proceed with the MVP (MVP_SPEC.md) under four gates: (1) pass the 200-document model test before launch; (2) confirm trial conversion and churn in the first quarter; (3) review AI cost per document monthly against ₱0.32 (worst) and ₱0.23 (target); (4) before phase 3, confirm research consent ≥ 60% and enough businesses per industry to publish without suppressing most of them.

## Appendix A — Monthly projection, worst case (50-50)

| Month | Direct customers | NCR | Partners | Research subscribers | Revenue | Costs (incl. business tax) | Profit before income tax |
|---|---|---|---|---|---|---|---|
| 1 | 94 | 17 | 45 | 0 | ₱32,186 | ₱16,357 | ₱15,828 |
| 2 | 188 | 34 | 89 | 0 | ₱64,371 | ₱28,807 | ₱35,564 |
| 3 | 282 | 50 | 134 | 0 | ₱96,557 | ₱41,257 | ₱55,300 |
| 4 | 376 | 67 | 179 | 0 | ₱128,743 | ₱53,706 | ₱75,036 |
| 5 | 470 | 84 | 223 | 0 | ₱160,929 | ₱66,156 | ₱94,773 |
| 6 | 564 | 101 | 268 | 0 | ₱193,114 | ₱78,606 | ₱114,509 |
| 7 | 657 | 118 | 313 | 0 | ₱246,196 | ₱91,598 | ₱154,597 |
| 8 | 751 | 134 | 357 | 0 | ₱281,406 | ₱104,139 | ₱177,267 |
| 9 | 845 | 151 | 402 | 0 | ₱316,615 | ₱116,679 | ₱199,936 |
| 10 | 939 | 168 | 447 | 0 | ₱351,825 | ₱129,220 | ₱222,606 |
| 11 | 1,033 | 185 | 491 | 0 | ₱387,035 | ₱141,760 | ₱245,275 |
| **12** | **1,127** | **202** | **536** | **0** | **₱422,245** | **₱154,301** | **₱267,944** |
| 13 | 1,258 | 225 | 581 | 3 | ₱486,144 | ₱361,783 | ₱124,360 |
| 14 | 1,404 | 251 | 625 | 4 | ₱542,811 | ₱399,367 | ₱143,445 |
| 15 | 1,567 | 280 | 670 | 5 | ₱604,114 | ₱442,377 | ₱161,737 |
| 16 | 1,750 | 313 | 715 | 7 | ₱670,871 | ₱489,358 | ₱181,513 |
| 17 | 1,953 | 350 | 759 | 8 | ₱743,081 | ₱540,309 | ₱202,772 |
| 18 | 2,180 | 390 | 804 | 9 | ₱821,835 | ₱596,025 | ₱225,810 |
| 19 | 2,433 | 436 | 849 | 10 | ₱907,680 | ₱656,902 | ₱250,778 |
| 20 | 2,716 | 486 | 893 | 11 | ₱1,001,704 | ₱723,734 | ₱277,970 |
| 21 | 3,032 | 543 | 938 | 12 | ₱1,104,727 | ₱797,118 | ₱307,609 |
| 22 | 3,384 | 606 | 983 | 14 | ₱1,217,567 | ₱877,648 | ₱339,919 |
| 23 | 3,778 | 676 | 1,027 | 15 | ₱1,341,859 | ₱966,515 | ₱375,344 |
| **24** | **4,217** | **755** | **1,072** | **16** | **₱1,478,421** | **₱1,082,456** | **₱395,965** |
| 25 | 4,707 | 843 | 1,117 | 17 | ₱1,628,891 | ₱1,190,096 | ₱438,794 |
| 26 | 5,254 | 940 | 1,161 | 18 | ₱1,794,903 | ₱1,308,731 | ₱486,171 |
| 27 | 5,865 | 1,050 | 1,206 | 19 | ₱1,978,366 | ₱1,440,001 | ₱538,365 |
| 28 | 6,547 | 1,172 | 1,251 | 21 | ₱2,181,190 | ₱1,585,412 | ₱595,778 |
| 29 | 7,308 | 1,308 | 1,295 | 22 | ₱2,405,556 | ₱1,746,470 | ₱659,086 |
| 30 | 8,157 | 1,460 | 1,340 | 23 | ₱2,653,917 | ₱1,924,921 | ₱728,996 |
| 31 | 9,105 | 1,630 | 1,385 | 24 | ₱2,929,274 | ₱2,122,939 | ₱806,335 |
| 32 | 10,164 | 1,819 | 1,429 | 25 | ₱3,234,898 | ₱2,342,896 | ₱892,003 |
| 33 | 11,345 | 2,031 | 1,474 | 26 | ₱3,573,790 | ₱2,586,965 | ₱986,824 |
| 34 | 12,664 | 2,267 | 1,519 | 28 | ₱3,950,311 | ₱2,858,310 | ₱1,092,001 |
| 35 | 14,136 | 2,530 | 1,563 | 29 | ₱4,368,552 | ₱3,159,894 | ₱1,208,658 |
| **36** | **15,779** | **2,824** | **1,608** | **30** | **₱4,833,421** | **₱3,495,276** | **₱1,338,145** |

## Appendix B — Monthly projection, best case (80-20)

| Month | Direct customers | NCR | Partners | Research subscribers | Revenue | Costs (incl. business tax) | Profit before income tax |
|---|---|---|---|---|---|---|---|
| 1 | 94 | 17 | 45 | 0 | ₱32,186 | ₱13,124 | ₱19,062 |
| 2 | 188 | 34 | 89 | 0 | ₱64,371 | ₱22,430 | ₱41,941 |
| 3 | 282 | 50 | 134 | 0 | ₱96,557 | ₱31,737 | ₱64,820 |
| 4 | 376 | 67 | 179 | 0 | ₱128,743 | ₱41,044 | ₱87,699 |
| 5 | 470 | 84 | 223 | 0 | ₱160,929 | ₱50,350 | ₱110,578 |
| 6 | 564 | 101 | 268 | 0 | ₱193,114 | ₱59,657 | ₱133,457 |
| 7 | 657 | 118 | 313 | 0 | ₱246,196 | ₱69,529 | ₱176,667 |
| 8 | 751 | 134 | 357 | 0 | ₱281,406 | ₱78,927 | ₱202,479 |
| 9 | 845 | 151 | 402 | 0 | ₱316,615 | ₱88,324 | ₱228,292 |
| 10 | 939 | 168 | 447 | 0 | ₱351,825 | ₱97,721 | ₱254,104 |
| 11 | 1,033 | 185 | 491 | 0 | ₱387,035 | ₱107,119 | ₱279,916 |
| **12** | **1,127** | **202** | **536** | **0** | **₱422,245** | **₱116,516** | **₱305,729** |
| 13 | 1,258 | 225 | 581 | 3 | ₱486,144 | ₱324,276 | ₱161,868 |
| 14 | 1,404 | 251 | 625 | 4 | ₱542,811 | ₱358,016 | ₱184,795 |
| 15 | 1,567 | 280 | 670 | 5 | ₱604,114 | ₱396,836 | ₱207,279 |
| 16 | 1,750 | 313 | 715 | 7 | ₱670,871 | ₱439,215 | ₱231,656 |
| 17 | 1,953 | 350 | 759 | 8 | ₱743,081 | ₱485,154 | ₱257,927 |
| 18 | 2,180 | 390 | 804 | 9 | ₱821,835 | ₱535,366 | ₱286,469 |
| 19 | 2,433 | 436 | 849 | 10 | ₱907,680 | ₱590,206 | ₱317,473 |
| 20 | 2,716 | 486 | 893 | 11 | ₱1,001,704 | ₱650,386 | ₱351,318 |
| 21 | 3,032 | 543 | 938 | 12 | ₱1,104,727 | ₱716,441 | ₱388,286 |
| 22 | 3,384 | 606 | 983 | 14 | ₱1,217,567 | ₱788,904 | ₱428,663 |
| 23 | 3,778 | 676 | 1,027 | 15 | ₱1,341,859 | ₱868,843 | ₱473,015 |
| **24** | **4,217** | **755** | **1,072** | **16** | **₱1,478,421** | **₱974,933** | **₱503,488** |
| 25 | 4,707 | 843 | 1,117 | 17 | ₱1,628,891 | ₱1,071,560 | ₱557,330 |
| 26 | 5,254 | 940 | 1,161 | 18 | ₱1,794,903 | ₱1,178,118 | ₱616,785 |
| 27 | 5,865 | 1,050 | 1,206 | 19 | ₱1,978,366 | ₱1,295,997 | ₱682,369 |
| 28 | 6,547 | 1,172 | 1,251 | 21 | ₱2,181,190 | ₱1,426,560 | ₱754,630 |
| 29 | 7,308 | 1,308 | 1,295 | 22 | ₱2,405,556 | ₱1,571,149 | ₱834,407 |
| 30 | 8,157 | 1,460 | 1,340 | 23 | ₱2,653,917 | ₱1,731,324 | ₱922,593 |
| 31 | 9,105 | 1,630 | 1,385 | 24 | ₱2,929,274 | ₱1,909,034 | ₱1,020,240 |
| 32 | 10,164 | 1,819 | 1,429 | 25 | ₱3,234,898 | ₱2,106,405 | ₱1,128,493 |
| 33 | 11,345 | 2,031 | 1,474 | 26 | ₱3,573,790 | ₱2,325,385 | ₱1,248,405 |
| 34 | 12,664 | 2,267 | 1,519 | 28 | ₱3,950,311 | ₱2,568,807 | ₱1,381,504 |
| 35 | 14,136 | 2,530 | 1,563 | 29 | ₱4,368,552 | ₱2,839,329 | ₱1,529,223 |
| **36** | **15,779** | **2,824** | **1,608** | **30** | **₱4,833,421** | **₱3,140,139** | **₱1,693,282** |

Costs include business tax, spread across each year's months by revenue. Corporate income tax is applied per year (section 6).

## Sources

- PSA 2023 List of Establishments: [BSP presentation](https://www.bsp.gov.ph/Inclusive%20Finance/EFLP/EFLP_MSMEs_01a.pdf), [DTI 2024 MSME statistics](https://www.dti.gov.ph/dti-knowledge-hub/dti-statistics/dti-msme-statistics), [DTI 2023 MSME Statistics in Brief](https://dtiwebfiles.s3.ap-southeast-1.amazonaws.com/MSME+Resources/2023+Philippine+MSME+Statistics+in+Brief_as+of+22+November+2024.pdf)
- PSA release schedule for ASPBI and QSPBI: [PSA statistical activities](https://psa.gov.ph/philippine-statistical-system/sds/stat-activities), [2024 QSPBI clearance](https://psa.gov.ph/press-releases?page=33)
- Research price benchmark: [Vendr on Statista](https://www.vendr.com/marketplace/statista), [Subger Statista overview](https://subger.com/en/service/statista)
- Accredited tax agents: [Manila Times](https://digitaledition.manilatimes.net/article/281822877658259)
- CPAs: [AccountablePH](https://www.accountable.ph/are-your-accountants-and-your-bookkeepers-certified-ours-are-at-accountableph), [PRC October 2025](https://prc.gov.ph/article/october-2025-licensure-examination-certified-public-accountants-results-released-five-5)
- Freelancers: [Rappler](https://www.rappler.com/bulletin-board/sss-dict-expand-social-security-coverage-freelancers/)
- AI prices: [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing), [Gemini media resolution](https://ai.google.dev/gemini-api/docs/media-resolution?hl=en), [BenchLM Gemini pricing Nov 2026](https://benchlm.ai/google/api-pricing); Claude Haiku 5.5 from Anthropic's published model pricing
- Cloud: [Supabase billing](https://supabase.com/docs/guides/platform/billing-on-supabase), [Supabase pricing 2026 (JetAdmin)](https://www.jetadmin.io/blog/supabase-pricing-2026-guide-to-plans-limits-and-real-world-costs/), [Cloudflare R2 vs Backblaze B2 (Tech Insider)](https://tech-insider.org/cloudflare-r2-vs-s3-vs-backblaze-b2-2026)
- Payments: [PayMongo fees and rates](https://developers.paymongo.com/docs/fees-and-rates), [HitPay vs PayMongo fees](https://hitpayapp.com/my/blog/hitpay-vs-paymongo-fees-in-2025-which-payment-gateway-saves-philippine-smes-more)
- Exchange rate: [30rates USD to PHP](https://30rates.com/usd-to-php-forecast-today-dollar-to-philippines-peso)
- Ad rates: [Superads Philippines Facebook CPM](https://www.superads.ai/facebook-ads-costs/cpm-cost-per-mille/philippines), [AdManage Facebook CPM by industry](https://admanage.ai/blog/facebook-cpm-benchmarks-by-industry), [Google Display Network CPM 2025](https://rockingweb.pages.dev/google-display-network-cpm-benchmarks-2025)
