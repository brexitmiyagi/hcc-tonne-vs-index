# What does Mine 7 actually realize against premium low-vol? Warrior's 10-Q says its premium low-vol coal is priced
# "in line with, or at a slight discount to" PLV FOB Australia. The reported net price is one equation with two
# unknowns, Mine 7's realization and the netback on Pacific High Vol A (sold CFR into Asia; Warrior pays the
# freight). discount_anatomy.py solves it by assuming Mine 7 at 100%. Here I break the circle with an independent
# freight number: Panamax US east coast to Japan, $44.35 a metric ton (Argus, 20 Apr 2026), as the Pacific penalty
# under the East Coast High Vol A index. Then Mine 7's realization is what's left.
# net + one-off = m7share x m7 + atl x HVA + pac x (HVA - freight)
# The earlier "drift monitor" used the East Coast relativity for every High Vol A ton and the 10-Q's gross
# realization % (measured against a different index average), which is why it read 60-82%. That method is dropped.
from common import rows, save, ST_PER_MT
import json
import os
from common import RESULTS

calls = {r["quarter"]: r for r in rows("index_prices_from_calls.csv")}
kp = {r["quarter"]: r for r in rows("quarterly_kpis.csv")}
fr = {r["route"]: float(r["usd_per_t"]) for r in rows("freight_to_india.csv")}
PACIFIC = {"Q3 2025": 0.38, "Q3 2026": 0.55}     # 10-Q / call geographic mix (Asia), as in discount_anatomy.py
ONE_OFF = {"Q3 2025": 0.0, "Q3 2026": 8.0}
FREIGHT_ST = fr["US east coast to Japan"] * ST_PER_MT
out, res = [], {}
for q in PACIFIC:
    plv, hva = float(calls[q]["plv_fob_aus_per_st"]), float(calls[q]["hva_east_coast_per_st"])
    h = float(calls[q]["hva_share_of_sales_pct"]) / 100
    p = PACIFIC[q]
    atl = h - p
    net = float(kp[q]["net_price_per_st"]) + ONE_OFF[q]
    m7 = (net - atl * hva - p * (hva - FREIGHT_ST)) / (1 - h)
    # what Mine 7 at 90% would require of the Pacific netback
    pac90 = (net - (1 - h) * 0.90 * plv - atl * hva) / p
    res[q] = {"m7_per_st": m7, "m7_pct": m7 / plv, "pacific_penalty_if_90": hva - pac90}
    out.append([q, round(plv), round(hva), round(100 * h), round(100 * p), round(net, 2), round(m7, 2), round(100 * m7 / plv, 1), round(hva - pac90, 2)])
    print(f"{q}: PLV ${plv:.0f}/st, East Coast High Vol A ${hva:.0f}, High Vol A {h:.0%} of sales ({p:.0%} Pacific), net price incl. one-off ${net:.2f}:"
          f" with a ${FREIGHT_ST:.2f}/st freight penalty on Pacific tons, Mine 7 realizes ${m7:.2f} = {m7/plv:.1%} of PLV."
          f" For Mine 7 to be at 90%, Pacific tons would have to sell only ${hva - pac90:.2f} under the East Coast index, less than the freight alone")
save("mine7_reconcile.csv", ["quarter", "plv_st", "hva_st", "hva_share_pct", "pacific_share_pct", "net_incl_one_off", "mine7_st", "mine7_pct_plv", "pacific_penalty_if_mine7_90"], out)
json.dump({"freight_st": FREIGHT_ST, "res": res}, open(os.path.join(RESULTS, "mine7_reconcile.json"), "w"), indent=1)

# Does it matter? Re-split the model's price between Mine 7 (95%) and Pacific High Vol A (freight penalty instead of
# the $46.98 gap) and rerun fair value. Total revenue at today's prices barely moves; the coal-price sensitivity does.
import io  # noqa: E402
import contextlib  # noqa: E402
with contextlib.redirect_stdout(io.StringIO()):
    import rating_anchor as RA
    import mine_by_mine as MB
base = RA.ev(RA.CAPM)
keep = MB.PAC_GAP
MB.PAC_GAP = FREIGHT_ST
s86 = RA.slide(0.86)
alt = RA.ev(RA.CAPM, grade={"p": (0.75, lambda y: 0.95), "d": (0.25, lambda y: 0.95 * s86(y))})
MB.PAC_GAP = keep
print(f"Fair value on the model's split (Mine 7 100%, Pacific gap ${keep}): ${base:.2f}; re-split (Mine 7 95%, Pacific penalty = freight): ${alt:.2f}")
d = json.load(open(os.path.join(RESULTS, "mine7_reconcile.json")))
d.update({"fv_model_split": base, "fv_resplit": alt})
json.dump(d, open(os.path.join(RESULTS, "mine7_reconcile.json"), "w"), indent=1)
