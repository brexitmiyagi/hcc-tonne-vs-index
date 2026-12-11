# Cash flow value per share under three High Vol A relativities, at three discount rates.
# The PLV deck is the Australian government's (Resources and Energy Quarterly, Sept 2026):
# US$233/t for 2026-27 and US$225/t for 2030-31, flat after. Metric tons, converted to short tons.
# Everything else is a stated assumption below. Change them and rerun.
import json
import os
from common import market, rows, save, ST_PER_MT, RESULTS

m = market()

TONS_M_ST = 14.5        # sales per year from 2027, million short tons (2026 guidance 13.0-14.0, Blue Creek still ramping)
HVA_SHARE = 0.68        # Q3 2026 mix; management said Q4 should look the same
CAPTURE = 0.865         # share of the mix-weighted index that ends up as net price (Q3 2025 87.5%, Q3 2026 85.4% ex inventory sale)
COST_FIXED = 83.6       # cash cost per short ton, fixed part (gives $97.9 at the 9M 2026 net price of $143.22)
COST_VAR = 0.10         # part of cash cost that moves with net price (royalties, some transport). My judgement.
E45X_PER_ST = 3.0       # 45X credit per ton, ends after 2029 (Q3 2026: $3.09)
SGA = 80.0              # $m a year (2026 guidance $75-85m)
CAPEX = 120.0           # $m sustaining a year (2026 guidance $105-115m)
DA_TAX = 250.0          # $m depreciation used to estimate taxable income (2026 guidance $225-250m)
TAX = 0.14              # FDDEI rate on export income, per the 10-Q
YEARS = list(range(2027, 2044))   # ~17 years: 233.3 Mt of reserves and Blue Creek resources at 14.5m short tons a year


def plv_mt(year):
    if year <= 2027:
        return m["plv_2026_27_usd_per_mt"]
    if year >= 2031:
        return m["plv_2030_31_usd_per_mt"]
    a, b = m["plv_2026_27_usd_per_mt"], m["plv_2030_31_usd_per_mt"]
    return a + (b - a) * (year - 2027) / 4


def year_cash(year, rel):
    plv = plv_mt(year) * ST_PER_MT
    net = CAPTURE * ((1 - HVA_SHARE) * plv + HVA_SHARE * rel * plv)
    cost = COST_FIXED + COST_VAR * net + (E45X_PER_ST if year > 2029 else 0)
    ebitda = TONS_M_ST * (net - cost) - SGA
    tax = TAX * max(0.0, ebitda - DA_TAX)
    return net, cost, ebitda, ebitda - CAPEX - tax


def value(rate, rel):
    pv = sum(year_cash(y, rel)[3] / (1 + rate) ** (y - 2026) for y in YEARS)
    net_cash = m["cash_2026_09_30_musd"] - m["special_dividend_musd"] - m["regular_dividend_q4_musd"] \
        - m["senior_notes_musd"] - m["finance_leases_musd"]
    return (pv + net_cash) / (m["diluted_shares_q3_2026_thousands"] / 1000)


def implied_rate(rel, price):
    lo, hi = -0.5, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if value(mid, rel) > price:
            lo = mid
        else:
            hi = mid
    return mid


def main():
    # beta: 5 years of monthly returns vs the S&P 500
    px = rows("monthly_adjclose_hcc_spx.csv")
    r_h = [float(b["hcc_adjclose"]) / float(a["hcc_adjclose"]) - 1 for a, b in zip(px, px[1:])]
    r_s = [float(b["spx_close"]) / float(a["spx_close"]) - 1 for a, b in zip(px, px[1:])]
    mh, ms = sum(r_h) / len(r_h), sum(r_s) / len(r_s)
    beta = sum((a - mh) * (b - ms) for a, b in zip(r_h, r_s)) / sum((b - ms) ** 2 for b in r_s)
    capm = m["ust10y_pct"] / 100 + beta * m["erp_pct"] / 100

    # the stock's own history: trailing FCF yield at year-end, 2017-2021 (before Blue Creek spending)
    hist = []
    for r in rows("history_fcf.csv"):
        fcf = float(r["cfo_musd"]) - float(r["capex_ppe_musd"]) - float(r["capex_mining_assets_musd"])
        cap = float(r["diluted_shares_m"]) * float(r["yearend_close"])
        hist.append(fcf / cap)
    hist_sorted = sorted(hist)
    hist_median = hist_sorted[len(hist_sorted) // 2]

    price = m["price_close_2026_12_10"]
    rels = {"today (69%)": 0.69, "halfway back (80%)": 0.80, "Q2 2025 level (92%)": 0.92}

    print(f"Beta {beta:.2f} over {len(r_h)} months; CAPM cost of equity {100*capm:.2f}%")
    print("Year-end trailing FCF yields 2017-2021: " + ", ".join(f"{100*h:.1f}%" for h in hist) + f"; median {100*hist_median:.1f}%")
    print(f"Price ${price}")
    print()
    for name, rel in rels.items():
        net, cost, e, f = year_cash(2027, rel)
        print(f"2027 at HVA relativity {name}: net ${net:.1f}/st, cost ${cost:.1f}, EBITDA ${e:.0f}m, FCF ${f:.0f}m, FCF yield {100*f/(price*m['diluted_shares_q3_2026_thousands']/1000):.1f}%")

    print()
    table = []
    votes_all = {}
    for name, rel in rels.items():
        imp = implied_rate(rel, price)
        rates = {"CAPM": capm, "own history": hist_median, "price-implied": imp}
        votes = []
        for rn, r in rates.items():
            v_mid = value(r, rel)
            v_lo = value(r + 0.05, rel)   # harsher rate
            v_hi = value(max(r - 0.05, 0.001), rel)  # kinder rate
            vote = "SELL" if price > v_hi else ("BUY" if price < v_lo else "HOLD")
            votes.append(vote)
            table.append([name, rn, round(100 * r, 2), round(v_mid, 2), round(v_lo, 2), round(v_hi, 2), vote])
            print(f"{name:22s} {rn:14s} rate {100*r:5.2f}%  value ${v_mid:7.2f}  band ${v_lo:7.2f}-${v_hi:7.2f}  {vote}")
        votes_all[name] = votes
        print(f"   price-implied return at ${price}: {100*imp:.1f}%")
    save("valuation_grid.csv", ["hva_relativity", "rate_basis", "rate_pct", "value_per_share", "value_at_rate_plus_5", "value_at_rate_minus_5", "vote"], table)

    base = "today (69%)"
    v_capm = value(capm, rels[base])
    target = v_capm * (1 + capm) - 4 * 0.08
    print()
    print(f"Base case (relativity stays at 69%): value at CAPM ${v_capm:.2f}; 12-month target ${target:.2f} "
          f"(a year at {100*capm:.2f}% less four $0.08 regular dividends)")
    for name, rel in rels.items():
        print(f"   {name}: value at CAPM ${value(capm, rel):.2f}")
    # relativity the price implies at CAPM
    lo, hi = 0.3, 1.2
    for _ in range(100):
        mid = (lo + hi) / 2
        if value(capm, mid) < price:
            lo = mid
        else:
            hi = mid
    print(f"HVA relativity that justifies ${price} at the CAPM rate: {100*mid:.1f}%")
    with open(os.path.join(RESULTS, "valuation_summary.json"), "w") as fh:
        json.dump({"beta": beta, "capm": capm, "hist_median": hist_median, "votes": votes_all,
                   "value_capm_base": v_capm, "target": target, "relativity_priced_in": mid}, fh, indent=1)


if __name__ == "__main__":
    main()


def relativity_curve():
    # value per share at the CAPM rate for each HVA relativity from 60% to 95%
    px = rows("monthly_adjclose_hcc_spx.csv")
    r_h = [float(b["hcc_adjclose"]) / float(a["hcc_adjclose"]) - 1 for a, b in zip(px, px[1:])]
    r_s = [float(b["spx_close"]) / float(a["spx_close"]) - 1 for a, b in zip(px, px[1:])]
    mh, ms = sum(r_h) / len(r_h), sum(r_s) / len(r_s)
    beta = sum((a - mh) * (b - ms) for a, b in zip(r_h, r_s)) / sum((b - ms) ** 2 for b in r_s)
    capm = m["ust10y_pct"] / 100 + beta * m["erp_pct"] / 100
    out = [[r, round(value(capm, r / 100), 2)] for r in range(60, 96)]
    save("value_vs_relativity.csv", ["hva_relativity_pct", "value_per_share_at_capm"], out)
    per_point = (value(capm, 0.80) - value(capm, 0.69)) / 11
    print(f"Each point of High Vol A relativity is worth about ${per_point:.2f} a share at the CAPM rate")


if __name__ == "__main__":
    relativity_curve()
