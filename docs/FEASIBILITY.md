# Takatax — Feasibility study

| | |
|---|---|
| Version | 1.0 |
| Date | November 2026 |
| Model | [`tools/financial_model.py`](../tools/financial_model.py) — run `python3 tools/financial_model.py out.json` to reproduce every figure |
| Basis | Every parse run maxed out (250 documents per run, 300 per Premium month); worst case 50-50 and best case 80-20 parsing splits; 900 : 100 customer split with 50 storage add-ons per 900 regular users |
| Related | [PRD.md](PRD.md) · [MVP_SPEC.md](MVP_SPEC.md) · [MARKET_RESEARCH.md](MARKET_RESEARCH.md) · [STRATEGY.md](STRATEGY.md) |

## 1. Summary

**Verdict: feasible.** Takatax is profitable in every year of the 36-month plan in both the worst and best cases, even with every run maxed out. The main conditions are reading accuracy (proved by the pre-launch model test), keeping AI cost per document at or below ₱0.32, and funding year-1 launch costs outside the operating model.

| | Worst case (50-50) | Best case (80-20) |
|---|---|---|
| AI cost per document | ₱0.32 | ₱0.23 |
| AI per maxed ₱199 run (250 docs) | ₱79.75 | ₱57.40 |
| AI per maxed Premium month (300 docs) | ₱95.70 | ₱68.88 |
| Net profit, year 1 | ₱1,326,909 | ₱1,523,796 |
| Net profit, year 2 | ₱2,092,516 | ₱2,736,528 |
| Net profit, year 3 | ₱6,619,462 | ₱8,568,041 |
| **Net profit, 36 months** | **₱10,038,887** | **₱12,828,364** |
| Month 36 profit before income tax | ₱1,239,177 | ₱1,593,832 |

| Feasibility area | Rating | Basis |
|---|---|---|
| Market | Feasible | 1.13M operating micro businesses; plan needs 1.4% by month 36 |
| Technical | Feasible | Tax engine prototype tested (31 tests); photo prep built and tested; reading pipeline uses available models at known prices |
| Legal and regulatory | Feasible with conditions | No filing on users' behalf; Data Privacy Act compliance required; lawyer review before launch |
| Operational | Feasible | Small team; cloud and storage stay ~1–4% of revenue |
| Financial | Feasible | Positive profit every month in both cases; worst-case lowest month ₱15,828 profit before income tax |

## 2. Market feasibility

| Data point | Value | Source |
|---|---|---|
| Operating micro enterprises (target proxy for sole proprietors) | 1,127,058 nationally | PSA 2023 List of Establishments (via BSP, DTI) |
| NCR share of establishments | 17.9% (223,705 of 1,246,373) → ~201,743 micro in NCR | DTI 2023 MSME Statistics in Brief |
| BIR-accredited tax agents | 5,358 | RNAB list, Feb 2022 (Manila Times) |
| Registered CPAs | ~200,000 | AccountablePH (2019: 191,977); ~200,000 cited for 2023 |
| Freelancers (upside, not modelled) | ~1.5M | SSS–DICT working estimate, Oct 2026 |

Targets: 0.1% of micro businesses by month 12 (1,127), 1.4% by month 36 (15,779). Partners: 20% of accredited tax agents (1,072) plus CPAs at half that (536) = 1,608 by month 36, ramping evenly from month 1.

Penetration check: 1.4% of the target market in three years, with a free calculator and a bookkeeper network as acquisition channels, is ambitious but within reach for a product priced per use. Sign-ups needed over 36 months: 18,426 at 2% monthly churn (21,069 at 4%).

## 3. Technical feasibility

| Component | Status | Evidence |
|---|---|---|
| Tax rules engine | Prototype built | `takatax/rules`, 31 passing tests (8%, OSD, itemized, cumulative 1701Q, 2551Q, SAWT, validation) |
| Photo prep | Built | `web/photo-prep`, 7 passing tests; browser check: blurry, dark and glare photos flagged; 6 photos in 0.8 s |
| Reading | Prototype (single Claude model); production pipeline specified | BACKEND.md section 6 |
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

Both cases leave margin on a maxed run: ₱199 − ₱79.75 = ₱119 worst case. Technical risk is accuracy, not cost; it is tested before launch (MVP_SPEC.md section 6).

## 4. Legal and regulatory feasibility

| Topic | Position |
|---|---|
| Filing with the BIR | Not done by Takatax. Users or their accredited bookkeepers file. No TSP certification needed for the MVP. |
| Tax advice | Takatax is a computation tool; disclaimers on every result; never called a "tax advisor". |
| Data Privacy Act (RA 10173) | TINs and tax returns are sensitive personal information: consent per purpose, encryption, row-level security, audit log, deletion, breach procedure, NPC registration check. |
| Bookkeepers filing for clients | Their obligation to hold BIR tax-agent accreditation (RR 11-2006 as amended); declared at sign-up and verified for the badge. |
| Ads | Contextual only; labelled "Sponsored"; advertisers responsible for BSP/SEC financial-ad rules. |
| Takatax's own taxes | 3% percentage tax under ₱3M revenue (year 1); VAT registration once over (year 2 onward); corporate income tax 20% up to ₱5M taxable income, 25% above. |

## 5. Operational feasibility

- **Team (from year 2, funded by the 10% staff line):** founder/product, one full-stack engineer, one operations and partner-success person; a partner CPA on retainer for engine reviews.
- **Cloud and storage:** ~$67–117 a month under 5,000 accounts; ~$750 a month at ~17,400 accounts (month 36), including tiered storage of ~35 TB.
- **Peaks:** deadline days (10th, 15th, 25th) handled by the job queue and pre-scaling.

## 6. Financial feasibility

### Assumptions

| Assumption | Value | Basis |
|---|---|---|
| Customer path | 1,127 by month 12; 11.6% monthly growth to 15,779 by month 36 | 0.1% / 1.4% targets |
| Customer split | 90% regular, 10% Premium; 50 storage add-ons per 900 regular | Business decision (900 : 100, 50) |
| Usage | **Every run maxed:** regular users run monthly (250 documents); Premium uses 300 documents every month; partner clients run monthly (250) | Worst-case usage |
| Prices | ₱199 run; ₱149 partner run; ₱800 Premium; ₱250 storage add-on | PRD.md section 8 |
| Partners | Even ramp to 1,608 by month 36, one client each | MARKET_RESEARCH.md section 2 |
| Boosts | ₱99 per 7 days (≈ ₱429 a month continuous); 15% of partners boosting; from month 7 | Assumption; validate after launch |
| Lender and bank ads | 12 ad views per account per month, 60% sold, ₱150 per 1,000 (~$2.4 CPM); from month 7 | Between Philippine Meta median (~$1.3) and global finance CPMs ($6–30) |
| Churn | 2% a month (affects sign-ups needed and trial cost) | Assumption; validate |
| Year-1 costs | **AI and cloud only** | Business decision; launch costs funded separately |
| Years 2–3 costs | AI, cloud, payment fees 2.5% (ads excluded), marketing 15%, other operating 5%, staff 10%, equipment 5% | Business decision |
| Taxes | Year 1: 3% percentage tax. Years 2–3: VAT (12/112 of VAT-inclusive prices, less input VAT on VAT-able costs). Corporate income tax 20% / 25% | NIRC as amended (CREATE) |

### Revenue by stream (same in both cases)

| Revenue stream | Year 1 | Year 2 | Year 3 | 36 months | Share |
|---|---|---|---|---|---|
| Regular parse runs (₱199) | ₱1,312,087 | ₱5,314,255 | ₱19,885,652 | ₱26,511,994 | 56.8% |
| Premium (₱800/month) | ₱586,080 | ₱2,373,760 | ₱8,882,480 | ₱11,842,320 | 25.4% |
| Storage add-ons (₱250/month) | ₱91,575 | ₱370,900 | ₱1,387,888 | ₱1,850,362 | 4.0% |
| Partner client runs (₱149) | ₱519,116 | ₱1,477,484 | ₱2,435,852 | ₱4,432,452 | 9.5% |
| Bookkeeper and CPA boosts | ₱163,835 | ₱638,095 | ₱1,051,994 | ₱1,853,924 | 4.0% |
| Lender and bank ads | ₱8,530 | ₱42,755 | ₱137,569 | ₱188,854 | 0.4% |
| **Total** | **₱2,681,223** | **₱10,217,249** | **₱33,781,435** | **₱46,679,906** | 100% |

Secondary income (boosts and ads) is ~4.4% of revenue. Boosts are meaningful (~₱1.85M over 36 months); lender and bank ads are small at Philippine ad rates (~₱189,000) and are better treated as a partnership channel than a revenue line.

### Profit and loss, worst case (50-50)

| | Year 1 | Year 2 | Year 3 | 36 months |
|---|---|---|---|---|
| **Revenue** | **₱2,681,223** | **₱10,217,249** | **₱33,781,435** | **₱46,679,906** |
| AI (maxed parsing) | –₱878,172 | –₱3,217,178 | –₱10,383,122 | –₱14,478,472 |
| Cloud and storage | –₱63,978 | –₱117,542 | –₱443,274 | –₱624,794 |
| Payment fees | ₱0 | –₱254,362 | –₱841,097 | –₱1,095,459 |
| Marketing (15%) | ₱0 | –₱1,532,587 | –₱5,067,215 | –₱6,599,803 |
| Other operating (5%) | ₱0 | –₱510,862 | –₱1,689,072 | –₱2,199,934 |
| Staff (10%) | ₱0 | –₱1,021,725 | –₱3,378,143 | –₱4,399,868 |
| Equipment (5%) | ₱0 | –₱510,862 | –₱1,689,072 | –₱2,199,934 |
| Business tax | 3% PT: –₱80,437 | VAT: –₱436,484 | VAT: –₱1,464,491 | –₱1,981,412 |
| Profit before income tax | ₱1,658,636 | ₱2,615,645 | ₱8,825,949 | ₱13,100,230 |
| Corporate income tax | 20%: –₱331,727 | 20%: –₱523,129 | 25%: –₱2,206,487 | –₱3,061,344 |
| **Net profit** | **₱1,326,909** | **₱2,092,516** | **₱6,619,462** | **₱10,038,887** |
| Net margin | 49.5% | 20.5% | 19.6% | 21.5% |

### Profit and loss, best case (80-20)

| | Year 1 | Year 2 | Year 3 | 36 months |
|---|---|---|---|---|
| **Revenue** | **₱2,681,223** | **₱10,217,249** | **₱33,781,435** | **₱46,679,906** |
| AI (maxed parsing) | –₱632,064 | –₱2,315,561 | –₱7,473,244 | –₱10,420,869 |
| Cloud and storage | –₱63,978 | –₱117,542 | –₱443,274 | –₱624,794 |
| Payment fees | ₱0 | –₱254,362 | –₱841,097 | –₱1,095,459 |
| Marketing (15%) | ₱0 | –₱1,532,587 | –₱5,067,215 | –₱6,599,803 |
| Other operating (5%) | ₱0 | –₱510,862 | –₱1,689,072 | –₱2,199,934 |
| Staff (10%) | ₱0 | –₱1,021,725 | –₱3,378,143 | –₱4,399,868 |
| Equipment (5%) | ₱0 | –₱510,862 | –₱1,689,072 | –₱2,199,934 |
| Business tax | 3% PT: –₱80,437 | VAT: –₱533,086 | VAT: –₱1,776,264 | –₱2,389,787 |
| Profit before income tax | ₱1,904,745 | ₱3,420,660 | ₱11,424,055 | ₱16,749,459 |
| Corporate income tax | 20%: –₱380,949 | 20%: –₱684,132 | 25%: –₱2,856,014 | –₱3,921,095 |
| **Net profit** | **₱1,523,796** | **₱2,736,528** | **₱8,568,041** | **₱12,828,364** |
| Net margin | 56.8% | 26.8% | 25.4% | 27.5% |

### Sensitivity (36-month net profit)

| Scenario | Worst case | Best case |
|---|---|---|
| Base | ₱10.04M | ₱12.83M |
| Year 1 also carries full operating costs (35%) and payment fees | ₱9.23M (year 1: ₱0.52M) | ₱12.02M (year 1: ₱0.72M) |
| No secondary income (no boosts, no ads) | ₱9.12M | ₱11.91M |
| Half the boost uptake (7.5% of partners) | ₱9.62M | ₱12.41M |
| Direct customers at half the plan | ₱5.81M | ₱7.20M |
| Churn 4% instead of 2% | ₱10.03M (sign-ups needed 21,069 vs 18,426) | — |

Takatax stays profitable in every scenario tested. The largest sensitivity is customer acquisition, not AI cost.

## 7. Funding

The model counts only AI and cloud in year 1. Launch needs separate money for:
- marketing to reach ~104 sign-ups a month (at the year-2 rate of ~₱334 per new customer: ~₱420,000 for year 1),
- people and equipment for the 12-week build and first year,
- payment fees (~₱67,000 on year-1 revenue),
- legal, CPA review, registration.

If year 1 carried the full 35% operating costs plus fees, it would still net ~₱0.52M (worst) to ~₱0.72M (best); so the business can fund its own operating costs from month 1 if those percentages hold. Real costs early on will be higher than percentages of small revenue, hence startup capital.

## 8. Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Accuracy below target | Medium | High | Model test gate; escalation; arithmetic checks; review screen; CPA-reviewed engine |
| Acquisition slower than plan | Medium | High | Calculator and community for organic reach; partner channel; marketing 15% from year 2; plan at half customers still nets ₱5.8M |
| AI prices rise | Low | Medium | Worst case already priced; model choice per step can change; daily spend cap |
| Regulatory change (BIR, NPC) | Low | Medium | No filing on users' behalf; lawyer review; BIR ruling if scope expands |
| Data breach | Low | High | RLS, encryption, audit log, least privilege, breach procedure |
| Partner adoption below 1,608 | Medium | Low | Partners are 9.5% of revenue; direct customers carry the plan |

## 9. Recommendation

Proceed with the MVP (MVP_SPEC.md) under three gates: (1) pass the 200-document model test before launch; (2) confirm trial conversion and churn in the first quarter; (3) review AI cost per document monthly against ₱0.32 (worst) and ₱0.23 (target).

## Appendix A — Monthly projection, worst case (50-50)

| Month | Direct customers | NCR | Partners | Revenue | Costs (incl. business tax) | Profit before income tax |
|---|---|---|---|---|---|---|
| 1 | 94 | 17 | 45 | ₱32,186 | ₱16,357 | ₱15,828 |
| 2 | 188 | 34 | 89 | ₱64,371 | ₱28,807 | ₱35,564 |
| 3 | 282 | 50 | 134 | ₱96,557 | ₱41,257 | ₱55,300 |
| 4 | 376 | 67 | 179 | ₱128,743 | ₱53,706 | ₱75,036 |
| 5 | 470 | 84 | 223 | ₱160,929 | ₱66,156 | ₱94,773 |
| 6 | 564 | 101 | 268 | ₱193,114 | ₱78,606 | ₱114,509 |
| 7 | 657 | 118 | 313 | ₱246,196 | ₱91,598 | ₱154,597 |
| 8 | 751 | 134 | 357 | ₱281,406 | ₱104,139 | ₱177,267 |
| 9 | 845 | 151 | 402 | ₱316,615 | ₱116,679 | ₱199,936 |
| 10 | 939 | 168 | 447 | ₱351,825 | ₱129,220 | ₱222,606 |
| 11 | 1,033 | 185 | 491 | ₱387,035 | ₱141,760 | ₱245,275 |
| **12** | **1,127** | **202** | **536** | **₱422,245** | **₱154,301** | **₱267,944** |
| 13 | 1,258 | 225 | 581 | ₱467,544 | ₱351,731 | ₱115,813 |
| 14 | 1,404 | 251 | 625 | ₱516,933 | ₱386,155 | ₱130,778 |
| 15 | 1,567 | 280 | 670 | ₱570,958 | ₱425,996 | ₱144,961 |
| 16 | 1,750 | 313 | 715 | ₱630,436 | ₱469,796 | ₱160,640 |
| 17 | 1,953 | 350 | 759 | ₱695,368 | ₱517,555 | ₱177,813 |
| 18 | 2,180 | 390 | 804 | ₱766,844 | ₱570,065 | ₱196,779 |
| 19 | 2,433 | 436 | 849 | ₱845,410 | ₱627,721 | ₱217,689 |
| 20 | 2,716 | 486 | 893 | ₱932,156 | ₱691,315 | ₱240,841 |
| 21 | 3,032 | 543 | 938 | ₱1,027,901 | ₱761,442 | ₱266,459 |
| 22 | 3,384 | 606 | 983 | ₱1,133,462 | ₱838,694 | ₱294,768 |
| 23 | 3,778 | 676 | 1,027 | ₱1,250,476 | ₱924,260 | ₱326,216 |
| **24** | **4,217** | **755** | **1,072** | **₱1,379,761** | **₱1,036,873** | **₱342,887** |
| 25 | 4,707 | 843 | 1,117 | ₱1,522,952 | ₱1,141,834 | ₱381,117 |
| 26 | 5,254 | 940 | 1,161 | ₱1,681,685 | ₱1,257,151 | ₱424,534 |
| 27 | 5,865 | 1,050 | 1,206 | ₱1,857,871 | ₱1,385,074 | ₱472,797 |
| 28 | 6,547 | 1,172 | 1,251 | ₱2,053,416 | ₱1,527,106 | ₱526,310 |
| 29 | 7,308 | 1,308 | 1,295 | ₱2,270,504 | ₱1,684,750 | ₱585,754 |
| 30 | 8,157 | 1,460 | 1,340 | ₱2,511,587 | ₱1,859,747 | ₱651,840 |
| 31 | 9,105 | 1,630 | 1,385 | ₱2,779,665 | ₱2,054,267 | ₱725,398 |
| 32 | 10,164 | 1,819 | 1,429 | ₱3,078,011 | ₱2,270,675 | ₱807,336 |
| 33 | 11,345 | 2,031 | 1,474 | ₱3,409,624 | ₱2,511,142 | ₱898,482 |
| 34 | 12,664 | 2,267 | 1,519 | ₱3,778,867 | ₱2,778,822 | ₱1,000,046 |
| 35 | 14,136 | 2,530 | 1,563 | ₱4,189,830 | ₱3,076,672 | ₱1,113,158 |
| **36** | **15,779** | **2,824** | **1,608** | **₱4,647,421** | **₱3,408,244** | **₱1,239,177** |

## Appendix B — Monthly projection, best case (80-20)

| Month | Direct customers | NCR | Partners | Revenue | Costs (incl. business tax) | Profit before income tax |
|---|---|---|---|---|---|---|
| 1 | 94 | 17 | 45 | ₱32,186 | ₱13,124 | ₱19,062 |
| 2 | 188 | 34 | 89 | ₱64,371 | ₱22,430 | ₱41,941 |
| 3 | 282 | 50 | 134 | ₱96,557 | ₱31,737 | ₱64,820 |
| 4 | 376 | 67 | 179 | ₱128,743 | ₱41,044 | ₱87,699 |
| 5 | 470 | 84 | 223 | ₱160,929 | ₱50,350 | ₱110,578 |
| 6 | 564 | 101 | 268 | ₱193,114 | ₱59,657 | ₱133,457 |
| 7 | 657 | 118 | 313 | ₱246,196 | ₱69,529 | ₱176,667 |
| 8 | 751 | 134 | 357 | ₱281,406 | ₱78,927 | ₱202,479 |
| 9 | 845 | 151 | 402 | ₱316,615 | ₱88,324 | ₱228,292 |
| 10 | 939 | 168 | 447 | ₱351,825 | ₱97,721 | ₱254,104 |
| 11 | 1,033 | 185 | 491 | ₱387,035 | ₱107,119 | ₱279,916 |
| **12** | **1,127** | **202** | **536** | **₱422,245** | **₱116,516** | **₱305,729** |
| 13 | 1,258 | 225 | 581 | ₱467,544 | ₱314,344 | ₱153,200 |
| 14 | 1,404 | 251 | 625 | ₱516,933 | ₱344,891 | ₱172,042 |
| 15 | 1,567 | 280 | 670 | ₱570,958 | ₱380,509 | ₱190,449 |
| 16 | 1,750 | 313 | 715 | ₱630,436 | ₱419,679 | ₱210,757 |
| 17 | 1,953 | 350 | 759 | ₱695,368 | ₱462,402 | ₱232,966 |
| 18 | 2,180 | 390 | 804 | ₱766,844 | ₱509,387 | ₱257,457 |
| 19 | 2,433 | 436 | 849 | ₱845,410 | ₱560,990 | ₱284,421 |
| 20 | 2,716 | 486 | 893 | ₱932,156 | ₱617,920 | ₱314,236 |
| 21 | 3,032 | 543 | 938 | ₱1,027,901 | ₱680,712 | ₱347,190 |
| 22 | 3,384 | 606 | 983 | ₱1,133,462 | ₱749,897 | ₱383,565 |
| 23 | 3,778 | 676 | 1,027 | ₱1,250,476 | ₱826,541 | ₱423,935 |
| **24** | **4,217** | **755** | **1,072** | **₱1,379,761** | **₱929,318** | **₱450,442** |
| 25 | 4,707 | 843 | 1,117 | ₱1,522,952 | ₱1,023,062 | ₱499,890 |
| 26 | 5,254 | 940 | 1,161 | ₱1,681,685 | ₱1,126,310 | ₱555,376 |
| 27 | 5,865 | 1,050 | 1,206 | ₱1,857,871 | ₱1,240,858 | ₱617,013 |
| 28 | 6,547 | 1,172 | 1,251 | ₱2,053,416 | ₱1,368,067 | ₱685,349 |
| 29 | 7,308 | 1,308 | 1,295 | ₱2,270,504 | ₱1,509,276 | ₱761,227 |
| 30 | 8,157 | 1,460 | 1,340 | ₱2,511,587 | ₱1,666,044 | ₱845,543 |
| 31 | 9,105 | 1,630 | 1,385 | ₱2,779,665 | ₱1,840,314 | ₱939,351 |
| 32 | 10,164 | 1,819 | 1,429 | ₱3,078,011 | ₱2,034,208 | ₱1,043,803 |
| 33 | 11,345 | 2,031 | 1,474 | ₱3,409,624 | ₱2,249,672 | ₱1,159,952 |
| 34 | 12,664 | 2,267 | 1,519 | ₱3,778,867 | ₱2,489,534 | ₱1,289,333 |
| 35 | 14,136 | 2,530 | 1,563 | ₱4,189,830 | ₱2,756,445 | ₱1,433,385 |
| **36** | **15,779** | **2,824** | **1,608** | **₱4,647,421** | **₱3,053,589** | **₱1,593,832** |

Costs include business tax, spread across each year's months by revenue. Corporate income tax is applied per year (section 6).

## Sources

- PSA 2023 List of Establishments: [BSP presentation](https://www.bsp.gov.ph/Inclusive%20Finance/EFLP/EFLP_MSMEs_01a.pdf), [DTI 2024 MSME statistics](https://www.dti.gov.ph/dti-knowledge-hub/dti-statistics/dti-msme-statistics), [DTI 2023 MSME Statistics in Brief](https://dtiwebfiles.s3.ap-southeast-1.amazonaws.com/MSME+Resources/2023+Philippine+MSME+Statistics+in+Brief_as+of+22+November+2024.pdf)
- Accredited tax agents: [Manila Times](https://digitaledition.manilatimes.net/article/281822877658259)
- CPAs: [AccountablePH](https://www.accountable.ph/are-your-accountants-and-your-bookkeepers-certified-ours-are-at-accountableph), [PRC October 2025](https://prc.gov.ph/article/october-2025-licensure-examination-certified-public-accountants-results-released-five-5)
- Freelancers: [Rappler](https://www.rappler.com/bulletin-board/sss-dict-expand-social-security-coverage-freelancers/)
- AI prices: [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing), [Gemini media resolution](https://ai.google.dev/gemini-api/docs/media-resolution?hl=en), [BenchLM Gemini pricing Nov 2026](https://benchlm.ai/google/api-pricing); Claude Haiku 5.5 from Anthropic's published model pricing
- Cloud: [Supabase billing](https://supabase.com/docs/guides/platform/billing-on-supabase), [Supabase pricing 2026 (JetAdmin)](https://www.jetadmin.io/blog/supabase-pricing-2026-guide-to-plans-limits-and-real-world-costs/), [Cloudflare R2 vs Backblaze B2 (Tech Insider)](https://tech-insider.org/cloudflare-r2-vs-s3-vs-backblaze-b2-2026)
- Payments: [PayMongo fees and rates](https://developers.paymongo.com/docs/fees-and-rates), [HitPay vs PayMongo fees](https://hitpayapp.com/my/blog/hitpay-vs-paymongo-fees-in-2025-which-payment-gateway-saves-philippine-smes-more)
- Exchange rate: [30rates USD to PHP](https://30rates.com/usd-to-php-forecast-today-dollar-to-philippines-peso)
- Ad rates: [Superads Philippines Facebook CPM](https://www.superads.ai/facebook-ads-costs/cpm-cost-per-mille/philippines), [AdManage Facebook CPM by industry](https://admanage.ai/blog/facebook-cpm-benchmarks-by-industry), [Google Display Network CPM 2025](https://rockingweb.pages.dev/google-display-network-cpm-benchmarks-2025), [Spiralytics Facebook ads costs](https://www.spiralytics.com/?p=15623)
