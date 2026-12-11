# Q4 2026 forecast built ton by ton, a quarterly three-statement roll for Q4 2026-Q4 2027, peer multiples
# on consensus, the PLV x relativity grid, bear/base/bull and the tariff cases. Valuation runs through
# mine_by_mine.py so every value in here comes from the same depleting-reserve model.
import json
import os
import mine_by_mine as MB
from common import rows, save, RESULTS, ST_PER_MT

m = MB.m
q4 = {r["item"]: float(r["value"]) for r in rows("q4_2026_inputs.csv")}
cons = {(r["ticker"], r["item"], r["period"]): float(r["value"]) for r in rows("consensus_and_peers.csv")}
SH, PRICE, CAPM = MB.SH, MB.PRICE, MB.CAPM

# ---------- Q4 2026, by bucket ----------
plv_st = q4["plv_q4_assumed_usd_per_mt"] * ST_PER_MT
tons = q4["tons_2026_guidance_mid_kst"] - q4["tons_9m_2026_kst"]
cost = q4["cash_cost_q4_assumed_per_st"]
DA_Q = q4["da_q3_2026_musd"]                 # Q4 D&A at the Q3 run rate; FY then lands inside the $225-250m guidance
INT_Q = -q4["net_interest_9m_2026_musd"] / 3  # net interest at the 9M 2026 average
TAX_R = 0.14
fy_da = q4["da_9m_2026_musd"] + DA_Q
assert q4["da_2026_guidance_low_musd"] <= fy_da <= q4["da_2026_guidance_high_musd"]


def q4_case(hva):
    net = (q4["mix_mine7_q4"] * plv_st + q4["mix_atlantic_hva_q4"] * hva
           + q4["mix_pacific_hva_q4"] * (hva - q4["pacific_gap_q3_per_st"]))
    eb = (net - cost) * tons / 1000 + q4["ebitda_bridge_other_musd_per_q"]
    ni = (eb - DA_Q + INT_Q) * (1 - TAX_R)
    return net, net * tons / 1000, eb, ni / SH


hva = q4["hva_q4_assumed_per_st"]
band = q4["hva_q4_band_per_st"]
net, rev_q4, ebitda_q4, eps_q4 = q4_case(hva)
lo_c, hi_c = q4_case(hva - band), q4_case(hva + band)
old_net = q4["gross_realization_q4"] * plv_st
print(f"Q4 D&A ${DA_Q:.1f}m (FY2026 ${fy_da:.1f}m vs guidance $225-250m), net interest ${INT_Q:.2f}m")
print(f"Q4 2026: PLV ${plv_st:.2f}/st, High Vol A ${hva:.0f}/st (assumed), {tons:,.0f}k st, cash cost ${cost:.0f}")
print(f"  bucket net price ${net:.2f}/st ({100*net/plv_st:.1f}% of PLV); the 66%-of-PLV shortcut gives ${old_net:.2f}")
print(f"  revenue ${rev_q4:.0f}m vs consensus ${cons[('HCC','revenue_musd','Q4 2026')]:.0f}m; adjusted EBITDA ${ebitda_q4:.0f}m"
      f" vs ${cons[('HCC','ebitda_musd','Q4 2026')]:.0f}m; EPS ${eps_q4:.2f} vs ${cons[('HCC','eps','Q4 2026')]:.2f}")
print(f"  High Vol A +/-${band:.0f}: EBITDA ${lo_c[2]:.0f}m to ${hi_c[2]:.0f}m, EPS ${lo_c[3]:.2f} to ${hi_c[3]:.2f}")
hva_needed = MB.solve(lambda h: q4_case(h)[2], cons[("HCC", "ebitda_musd", "Q4 2026")], 100, 250)
print(f"  High Vol A needed to hit consensus EBITDA: ${hva_needed:.2f}/st")

# ---------- quarterly three-statement, Q4 2026 to Q4 2027 ----------
bs = {"cash": 437.1, "ar": 246.2, "inv": 214.6, "oca": 1000.4 - 437.1 - 246.2 - 214.6, "nca": 2961.7 - 1000.4,
      "cl": 238.0, "debt": 154.8, "dtl": 60.0, "aro": 64.5, "ol": 623.0 - 238.0 - 154.8 - 60.0 - 64.5, "eq": 2338.7}
import scenario_tree as ST
y27_t = dict(MB.schedule(MB.BASE_RES))[2027]
tons27 = sum(y27_t.values())
_p = ST.flow(2027, y27_t, 0.69, "kpmg:202.5")       # 2027 on the KPMG survey median ($224.5/mt), 69% relativity
rev27, eb27y = sum(v[0] for v in _p.values()), sum(v[1] for v in _p.values())
_ps = ST.flow(2027, y27_t, 0.69, "spot")
_pw = ST.flow(2027, y27_t, 0.69, "westpac")
eb27_w = sum(v[1] for v in _pw.values())
print(f"FY2027 on Westpac: EBITDA ${eb27_w:.0f}m")
rev27_spot, eb27_spot = sum(v[0] for v in _ps.values()), sum(v[1] for v in _ps.values())
quarters = []
for qn in ["Q4 2026", "Q1 2027", "Q2 2027", "Q3 2027", "Q4 2027"]:
    if qn == "Q4 2026":
        rev, eb, capex, divs = rev_q4, ebitda_q4, 15 + 28, 106 + 4.2   # Q4 sustaining + Blue Creek; special + regular
    else:
        rev, eb, capex, divs = rev27 / 4, eb27y / 4, MB.CAPEX_PER_ST * tons27 / 4, 0.08 * SH
    ebt = eb - DA_Q + INT_Q
    ni = ebt - TAX_R * max(ebt, 0)
    cfo = ni + DA_Q          # working capital held flat
    bs["cash"] += cfo - capex - divs
    bs["nca"] += capex - DA_Q
    bs["eq"] += ni - divs
    assets = bs["cash"] + bs["ar"] + bs["inv"] + bs["oca"] + bs["nca"]
    liab_eq = bs["cl"] + bs["debt"] + bs["dtl"] + bs["aro"] + bs["ol"] + bs["eq"]
    assert abs(assets - liab_eq) < 0.01, qn
    quarters.append([qn, round(rev, 1), round(eb, 1), round(DA_Q, 1), round(ni, 1), round(ni / SH, 2), round(cfo, 1),
                     round(capex, 1), round(divs, 1), round(bs["cash"], 1), round(assets, 1), round(bs["eq"], 1)])
save("three_statement_quarterly.csv", ["quarter", "revenue", "adj_ebitda", "da", "net_income", "eps", "cfo", "capex",
                                       "dividends", "cash_end", "total_assets", "equity"], quarters)
for q in quarters:
    print(f"  {q[0]}: revenue {q[1]:7.1f}  EBITDA {q[2]:6.1f}  NI {q[4]:6.1f}  EPS {q[5]:5.2f}  cash {q[9]:7.1f}  assets {q[10]:7.1f}")
eb27 = sum(q[2] for q in quarters[1:]); eps27 = sum(q[5] for q in quarters[1:]); rv27 = sum(q[1] for q in quarters[1:])
print(f"FY2027 on the spot deck instead: revenue ${rev27_spot:.0f}m, EBITDA ${eb27_spot:.0f}m")
print(f"FY2027 at 69% on the broker median: revenue ${rv27:.0f}m vs ${cons[('HCC','revenue_musd','FY2027')]:.0f}m; EBITDA ${eb27:.0f}m vs"
      f" ${cons[('HCC','ebitda_musd','FY2027')]:.0f}m; EPS ${eps27:.2f} vs ${cons[('HCC','eps','FY2027')]:.2f}")

# ---------- peers, consensus on consensus ----------
mult = {t: cons[(t, "tev_musd", "latest")] / cons[(t, "ebitda_musd", "FY2027")] for t in ("HCC", "AMR", "CNR", "BTU", "METC")}
used = ("AMR", "CNR")
peer_mult = sum(mult[t] for t in used) / len(used)
nc_now = m["cash_2026_09_30_musd"] - m["special_dividend_musd"] - m["regular_dividend_q4_musd"] \
    - m["senior_notes_musd"] - m["finance_leases_musd"]
peer_value = (peer_mult * cons[("HCC", "ebitda_musd", "FY2027")] + nc_now) / SH
peer_on_mine = (peer_mult * eb27 + nc_now) / SH
print("\nEV / 2027 consensus EBITDA: " + ", ".join(f"{t} {v:.2f}x" for t, v in mult.items()))
print(f"AMR and CNR average {peer_mult:.2f}x on HCC consensus EBITDA ${cons[('HCC','ebitda_musd','FY2027')]:.0f}m"
      f" + net cash ${nc_now:.1f}m = ${peer_value:.2f}/share; on my ${eb27:.0f}m it is ${peer_on_mine:.2f}")
print(f"HCC trades at a {100*(mult['HCC']/peer_mult-1):.0f}% premium to that average on the Street's own numbers")

# ---------- grid: flat PLV x flat relativity ----------
flat = lambda r: (lambda y: r)
grid, plvs, rels = [], [180, 200, 220, 233, 250, 270], [0.60, 0.65, 0.69, 0.75, 0.80, 0.86, 0.92]
print("\nValue per share at CAPM, mine by mine, flat PLV ($/mt) x flat relativity")
for p in plvs:
    vals = [round(MB.value(CAPM, flat(r), MB.BASE_RES, plv=p), 2) for r in rels]
    grid.append([p] + vals)
    print(f"  ${p:>4d}  " + "".join(f"{v:9.2f}" for v in vals))
save("sensitivity_plv_relativity.csv", ["plv_usd_per_mt"] + [f"rel_{int(100*r)}" for r in rels], grid)

# ---------- bear / base / bull ----------
sc = [("Bear: PLV $200/mt flat (roughly the 2025 level), relativity 69%", 0.25, MB.value(CAPM, flat(0.69), True, plv=200)),
      ("Base: government deck, 50/50 relativity paths, reserves plus Blue Creek resources", 0.50, MB.blended(CAPM)),
      ("Bull: PLV $250/mt flat, relativity to 79% by 2029, plus resources", 0.25, MB.value(CAPM, MB.recovers, True, plv=250))]
repl = 0.5 * MB.value(CAPM, MB.stays, True, extra_m7_mt=20) + 0.5 * MB.value(CAPM, MB.recovers, True, extra_m7_mt=20)
ev = sum(p * v for _, p, v in sc)
for n_, p, v in sc:
    print(f"  {p:.0%}  {n_}: ${v:.2f}")
print(f"Probability-weighted value ${ev:.2f}")

# ---------- tariff cases ----------
# 28% today = 3% MFN + 15% (Feb 2025, tied to the fentanyl tariff the Supreme Court struck down) + the 10% China kept
# when it suspended the other 24% of its 2025 reciprocal duty.
# 13% = only the 15% goes. 3% = both retaliatory layers go, MFN stays.
print("\nTariff cases on a $155 High Vol A cargo, uplift as a share of PLV $225/st:")
tcases = []
for new in (0.13, 0.03):
    for pt in (0.5, 1.0):
        saving = (0.28 - new) * 155
        rel = 0.69 + saving * pt / 225
        v = MB.value(CAPM, flat(rel), MB.BASE_RES)
        tcases.append([new, pt, round(saving, 2), round(100 * rel, 1), round(v, 2)])
        print(f"  duty to {new:.0%}, seller keeps {pt:.0%}: saving ${saving:.2f}/st -> relativity {100*rel:.1f}% -> ${v:.2f}")
save("tariff_cut_cases.csv", ["new_duty", "pass_through", "saving_per_st", "relativity_pct", "value"], tcases)

# ---------- target: the scenario tree (scenario_tree.py); peers are only a cross-check ----------
mb = json.load(open(os.path.join(RESULTS, "mine_by_mine_summary.json")))
tr = json.load(open(os.path.join(RESULTS, "tree_summary.json")))
dcf_target = tr["target"]
blend_target = dcf_target
exp_ret = tr["exp_ret"]
print(f"\n12-month value from the scenario tree ${dcf_target:.2f} (expected return {100*exp_ret:.1f}%); peer cross-check ${peer_value:.2f}")
json.dump({"q4_ebitda": ebitda_q4, "q4_eps": eps_q4, "q4_rev": rev_q4, "q4_net": net, "q4_tons": tons,
           "q4_ebitda_band": [lo_c[2], hi_c[2]], "fy_da": fy_da, "da_q": DA_Q, "int_q": INT_Q, "q4_eps_band": [lo_c[3], hi_c[3]], "q4_old_net": old_net,
           "hva_needed": hva_needed, "eb27": eb27, "eb27_w": eb27_w, "rev27_spot": rev27_spot, "eb27_spot": eb27_spot, "eps27": eps27, "rev27": rv27, "mult": mult,
           "peer_mult": peer_mult, "peer_value": peer_value, "peer_on_mine": peer_on_mine, "nc_now": nc_now,
           "scenarios": [[n_, p, v] for n_, p, v in sc], "ev": ev, "replacement_case": repl, "dcf_target": dcf_target,
           "blend_target": blend_target, "exp_ret": exp_ret, "tariff": tcases},
          open(os.path.join(RESULTS, "model_summary.json"), "w"), indent=1)
