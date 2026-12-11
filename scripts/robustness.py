# Does the call survive the obvious objections? Each case changes one thing and reruns the 60-outcome tree.
#   grade:   the brokers forecast a lower grade; divide their prices by the average Australian low-vol HCC
#            relativity to premium low-vol from Warrior's calls (Q2 2025 to Q3 2026)
#   flex:    25% of cash cost moves with price instead of 10% (fixed part re-fitted to the 9M 2026 cost), and
#            any mine that loses cash idles that year
#   req:     the Australian government's premium hard coking coal forecast instead of the brokers
#   spot:    the 17 Nov 2026 spot held flat in today's money
import json
import os
import mine_by_mine as MB
import scenario_tree as ST
from common import rows, save, RESULTS

calls = rows("index_prices_from_calls.csv")
lv = [float(r["lvhcc_relativity_pct"]) for r in calls if r["lvhcc_relativity_pct"]]
GRADE = sum(lv) / len(lv) / 100
PRICE, CAPM, HIST = MB.PRICE, MB.CAPM, MB.HIST
NET_9M, COST_9M = 143.22, 97.89


def rule(evf):
    lo, hi = -0.3, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if evf(mid) > PRICE else (lo, mid)
    votes = []
    for r in (CAPM, HIST, mid):
        soft, hard = evf(max(r - 0.05, 0.001)), evf(r + 0.05)
        votes.append("SELL" if PRICE > soft else ("BUY" if PRICE < hard else "HOLD"))
    top = max(set(votes), key=votes.count)
    return votes, (top if votes.count(top) >= 2 else "HOLD")   # no majority: HOLD


ORIG = (MB.V.COST_VAR, MB.LEG_FIXED, MB.BC_FIXED)


def set_flex(on):
    if not on:
        MB.V.COST_VAR, MB.LEG_FIXED, MB.BC_FIXED = ORIG
        ST.IDLE = False
        return
    MB.V.COST_VAR = 0.25
    blend = COST_9M - 0.25 * NET_9M          # re-fit so the 9M 2026 cash cost is still reproduced
    MB.LEG_FIXED = blend + MB.GAP_BC * MB.BC_SHARE_9M
    MB.BC_FIXED = MB.LEG_FIXED - MB.GAP_BC
    ST.IDLE = True


def one_deck(name):
    def ev(rate):
        return sum(pr * pm * ST.value(rate, path, name, ext) for _, (pr, path) in ST.RELS.items()
                   for _, (pm, ext) in ST.M7.items())
    return ev


cases = []
for label, grade, flex, deck in (("Base: brokers, 10% flexible cost", 1.0, False, None),
                                 ("Brokers read as a lower grade", GRADE, False, None),
                                 ("25% flexible cost and idling", 1.0, True, None),
                                 ("Lower grade plus flexible cost and idling", GRADE, True, None),
                                 ("Australian government deck", 1.0, False, "req"),
                                 ("Government deck, flexible cost and idling", 1.0, True, "req"),
                                 ("Spot held flat (check)", 1.0, False, "spot")):
    ST.GRADE = grade
    set_flex(flex)
    evf = ST.ev if deck is None else one_deck(deck)
    v = evf(CAPM)
    votes, r = rule(evf)
    tgt = v * (1 + CAPM) - 4 * 0.08
    cases.append([label, round(v, 2), round(tgt, 2), round(100 * ((tgt + 0.32) / PRICE - 1), 1), "/".join(votes), r])
    print(f"{label:45s} value ${v:7.2f}  12m ${tgt:7.2f}  {' '.join(votes)} -> {r}")
ST.GRADE = 1.0
set_flex(True)
tf = sorted(ST.tree(CAPM), key=lambda x: x[4])
def pct(t, f):
    c = 0
    for *_, p_, v in t:
        c += p_
        if c >= f - 1e-9:
            return v
flex_dist = [tf[0][4], pct(tf, 0.1), pct(tf, 0.5), pct(tf, 0.9), tf[-1][4]]
print(f"Flexible cost and idling: min ${flex_dist[0]:.2f}, 10th ${flex_dist[1]:.2f}, median ${flex_dist[2]:.2f}, 90th ${flex_dist[3]:.2f}, max ${flex_dist[4]:.2f}")
set_flex(False)
above = sum(1 for v in ST.BROKERS.values() if v / GRADE >= 252.43)
print(f"Grade factor {GRADE:.3f} (average of {len(lv)} quarters). Brokers' long-term range read as lower grade:"
      f" ${min(ST.BROKERS.values())/GRADE:.0f}-${max(ST.BROKERS.values())/GRADE:.0f}, median ${202.5/GRADE:.0f};"
      f" {above} of 10 at or above $252")
# which grade do the brokers forecast? Compare their 2026 median with what each grade actually averaged in 2026
q26 = [r for r in calls if r["quarter"].endswith("2026") and r["plv_fob_aus_per_st"]]
plv26 = [float(r["plv_fob_aus_per_st"]) / 0.907185 for r in q26]
lv26 = [float(r["plv_fob_aus_per_st"]) / 0.907185 * float(r["lvhcc_relativity_pct"]) / 100 for r in q26]
q4 = 250.0   # Westpac Dec-26 quarter forecast for premium low-vol
plv_2026 = (sum(plv26) + q4) / (len(plv26) + 1)
lv_2026 = (sum(lv26) + q4 * GRADE) / (len(lv26) + 1)
print(f"2026 so far ({len(q26)} quarters from Warrior's calls) plus Westpac Q4: premium low-vol about ${plv_2026:.0f}/mt,"
      f" Australian low-vol HCC about ${lv_2026:.0f}/mt; brokers' 2026 median $241")
save("robustness.csv", ["case", "value", "value_12m", "expected_return_pct", "votes", "rule"], cases)
json.dump({"flex_dist": flex_dist, "plv_2026": plv_2026, "lv_2026": lv_2026, "grade": GRADE, "above_graded": above, "cases": cases}, open(os.path.join(RESULTS, "robustness.json"), "w"), indent=1)
