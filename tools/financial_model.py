"""Takatax 36-month financial model (worst = 50-50 parsing split, best = 80-20).

Revenue streams: parse runs, Premium, storage add-ons, partner client runs,
bookkeeper/CPA boosts, lender/bank ads, paid MCP research access.

Every run is maxed: 250 documents per ₱199 / ₱149 run, 300 per Premium month.
"""
import json, sys

FX = 63.0
MICRO_PH = 1_127_058
NCR_SHARE = 201_743 / 1_127_058
T12, T36 = round(MICRO_PH * 0.001), round(MICRO_PH * 0.014)
G = (T36 / T12) ** (1 / 24)
CHURN = 0.02
PARTNERS_M36 = 1_608           # 20% of 5,358 accredited tax agents + CPAs at half
BOOST_UPTAKE = 0.15            # share of active partners boosting continuously
BOOST_MONTH = 99 * 52 / 12     # ₱99 per 7 days, continuous ≈ ₱429/month
AD_VIEWS = 12                  # ad-bearing page views per account per month
AD_FILL = 0.60                 # share of those views sold
AD_CPM = 150.0                 # ₱ per 1,000 sold impressions (~$2.4)
SECONDARY_START = 7            # boosts and lender/bank ads launch in month 7
RESEARCH_START = 13            # paid MCP research access launches in month 13
RESEARCH_SUBS = (3, 30)        # subscribers at month 13 and month 36 (linear ramp)
RESEARCH_PRICE = 0.5 * 2_500 + 0.5 * 9_900   # 50% academic ₱2,500 + 50% professional ₱9,900 per month
RESEARCH_HOSTING = 20 * 63     # MCP server and aggregation jobs, ~$20/month
FEE = 0.025
OPEX = dict(marketing=0.15, other=0.05, staff=0.10, equipment=0.05)

CASES = {
    "worst": dict(label="Worst case (50-50)", doc=0.17 + 0.5 * 0.05 + 0.20 * 0.62),
    "best": dict(label="Best case (80-20)", doc=0.17 + 0.2 * 0.05 + 0.08 * 0.62),
}


def direct_active(m):
    return T12 * m / 12 if m <= 12 else T12 * G ** (m - 12)


def cloud_month(accounts, gb):
    if accounts < 5000:
        st = (max(gb * 0.2 - 100, 0) * 0.021 + gb * 0.8 * 0.006) if gb >= 3000 else max(gb - 100, 0) * 0.021
        usd = 59 + st + max(gb * 0.10 - 250, 0) * 0.09
    else:
        usd = 404 + max(gb * 0.2 - 100, 0) * 0.021 + gb * 0.8 * 0.006 + max(gb * 0.2 * 0.10 - 250, 0) * 0.09
    return usd * FX


def run(case):
    doc = CASES[case]["doc"]
    run_ai, prem_ai, trial_ai = 250 * doc, 300 * doc, 11 * doc
    months, years = [], {y: {} for y in (1, 2, 3)}
    for m in range(1, 37):
        d = direct_active(m)
        signups = d - direct_active(m - 1) * (1 - CHURN) if m > 1 else d
        dr = round(d)
        reg, prem = dr * 0.9, dr * 0.1
        stor = reg * 50 / 900
        partners = PARTNERS_M36 * m / 36
        accounts = dr + partners
        gb = (reg + partners) * 0.3 + prem * 15 + stor * 5
        rev_runs = reg * 199
        rev_prem = prem * 800
        rev_stor = stor * 250
        rev_partner = partners * 149
        on = m >= SECONDARY_START
        rev_boost = partners * BOOST_UPTAKE * BOOST_MONTH if on else 0.0
        rev_ads = accounts * AD_VIEWS * AD_FILL * AD_CPM / 1000 if on else 0.0
        if m >= RESEARCH_START:
            subs = RESEARCH_SUBS[0] + (RESEARCH_SUBS[1] - RESEARCH_SUBS[0]) * (m - RESEARCH_START) / (36 - RESEARCH_START)
        else:
            subs = 0.0
        rev_research = subs * RESEARCH_PRICE
        rev = rev_runs + rev_prem + rev_stor + rev_partner + rev_boost + rev_ads + rev_research
        ai = reg * run_ai + prem * prem_ai + partners * run_ai + signups * trial_ai
        cloud = cloud_month(accounts, gb) + (RESEARCH_HOSTING if m >= RESEARCH_START else 0.0)
        y = (m - 1) // 12 + 1
        if y == 1:  # year 1: AI and cloud only
            fees = 0.0
            opex = {k: 0.0 for k in OPEX}
        else:
            fees = FEE * (rev - rev_ads)  # ads invoiced by bank transfer
            opex = {k: v * rev for k, v in OPEX.items()}
        row = dict(m=m, direct=dr, ncr=round(dr * NCR_SHARE), signups=round(signups), partners=round(partners),
                   accounts=round(accounts), gb=gb, rev_runs=rev_runs, rev_prem=rev_prem, rev_stor=rev_stor,
                   rev_partner=rev_partner, rev_boost=rev_boost, rev_ads=rev_ads, research_subs=subs, rev_research=rev_research, rev=rev, ai=ai, cloud=cloud,
                   fees=fees, **opex)
        row["costs"] = ai + cloud + fees + sum(opex.values())
        months.append(row)
        acc = years[y]
        for k, v in row.items():
            if k != "m":
                acc[k] = acc.get(k, 0) + v
    # taxes per year
    for y, acc in years.items():
        rev = acc["rev"]
        vatable = acc["ai"] + acc["fees"] + acc["cloud"] + acc["marketing"] + acc["other"] + acc["equipment"]
        if rev > 3_000_000:
            acc["btax_kind"] = "VAT"
            acc["btax"] = max((rev - vatable) * 12 / 112, 0)
        else:
            acc["btax_kind"] = "3% percentage tax"
            acc["btax"] = rev * 0.03
        acc["pbt"] = rev - acc["costs"] - acc["btax"]
        acc["cit_rate"] = 0.20 if acc["pbt"] <= 5_000_000 else 0.25
        acc["cit"] = max(acc["pbt"], 0) * acc["cit_rate"]
        acc["net"] = acc["pbt"] - acc["cit"]
        # spread business tax across months of the year in proportion to revenue
        for r in months[(y - 1) * 12:y * 12]:
            r["btax"] = acc["btax"] * r["rev"] / rev
            r["profit"] = r["rev"] - r["costs"] - r["btax"]
    return dict(case=case, label=CASES[case]["label"], doc=doc, run_ai=run_ai, prem_ai=prem_ai, trial_ai=trial_ai,
                months=months, years=years)


if __name__ == "__main__":
    out = {c: run(c) for c in CASES}
    json.dump(out, open(sys.argv[1], "w"), default=float)
    for c, r in out.items():
        print(r["label"], f"doc ₱{r['doc']:.3f} run ₱{r['run_ai']:.2f} prem ₱{r['prem_ai']:.2f}")
        tot = {}
        for y, a in r["years"].items():
            print(f"  Y{y}: rev {a['rev']:,.0f} (runs {a['rev_runs']:,.0f} prem {a['rev_prem']:,.0f} stor {a['rev_stor']:,.0f} "
                  f"partner {a['rev_partner']:,.0f} boost {a['rev_boost']:,.0f} ads {a['rev_ads']:,.0f}) | AI {a['ai']:,.0f} cloud {a['cloud']:,.0f} "
                  f"fees {a['fees']:,.0f} opex {a['marketing']+a['other']+a['staff']+a['equipment']:,.0f} | {a['btax_kind']} {a['btax']:,.0f} "
                  f"| PBT {a['pbt']:,.0f} ({a['pbt']/a['rev']:.0%}) CIT{a['cit_rate']:.0%} {a['cit']:,.0f} NET {a['net']:,.0f} ({a['net']/a['rev']:.1%})")
            for k in ("rev", "net", "rev_boost", "rev_ads", "rev_research"):
                tot[k] = tot.get(k, 0) + a[k]
        print("  36m:", {k: round(v) for k, v in tot.items()})
        m36 = r["months"][-1]
        print("  M36:", {k: round(m36[k]) for k in ("direct", "partners", "accounts", "rev", "costs", "profit", "rev_boost", "rev_ads")})
