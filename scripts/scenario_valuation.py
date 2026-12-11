# The base case I rate on. Two paths for High Vol A relativity, weighted 50/50 (my judgement, stated):
#   stays: 69% for the whole life of the reserves
#   recovers: 69% in 2027, rising in a straight line to 79% by 2029, flat after. 79% is the average
#             US met export price as % of PLV from Q1 2024 to Q3 2025 (tariff_wall.py), before the rally.
# Then the same three-rate grid and +/-5 point bands as valuation.py.
import json
import os
import valuation as V
from common import RESULTS, save

s = json.load(open(os.path.join(RESULTS, "valuation_summary.json")))
capm, hist = s["capm"], s["hist_median"]
price = V.m["price_close_2026_12_10"]
W = 0.5


def value_path(rate, path):
    pv = sum(V.year_cash(y, path(y))[3] / (1 + rate) ** (y - 2026) for y in V.YEARS)
    m = V.m
    nc = m["cash_2026_09_30_musd"] - m["special_dividend_musd"] - m["regular_dividend_q4_musd"] \
        - m["senior_notes_musd"] - m["finance_leases_musd"]
    return (pv + nc) / (m["diluted_shares_q3_2026_thousands"] / 1000)


stays = lambda y: 0.69
recovers = lambda y: 0.69 + (0.79 - 0.69) * min(max(y - 2027, 0), 2) / 2


def blended(rate):
    return W * value_path(rate, stays) + (1 - W) * value_path(rate, recovers)


lo, hi = -0.5, 1.0
for _ in range(200):
    mid = (lo + hi) / 2
    if blended(mid) > price:
        lo = mid
    else:
        hi = mid
implied = mid

rows_out, votes = [], []
for name, r in (("CAPM", capm), ("own history", hist), ("price-implied", implied)):
    v, v_hard, v_soft = blended(r), blended(r + 0.05), blended(max(r - 0.05, 0.001))
    vote = "SELL" if price > v_soft else ("BUY" if price < v_hard else "HOLD")
    votes.append(vote)
    rows_out.append([name, round(100 * r, 2), round(v, 2), round(v_hard, 2), round(v_soft, 2), vote])
    print(f"{name:14s} rate {100*r:5.2f}%  blended value ${v:6.2f}  band ${v_hard:6.2f}-${v_soft:6.2f}  {vote}")
save("scenario_grid.csv", ["rate_basis", "rate_pct", "value", "value_at_rate_plus_5", "value_at_rate_minus_5", "vote"], rows_out)

v_s, v_r = value_path(capm, stays), value_path(capm, recovers)
v_b = blended(capm)
target = v_b * (1 + capm) - 4 * 0.08
per10 = (v_r - v_s) * 0.10
print(f"\nAt CAPM: stays ${v_s:.2f}, recovers ${v_r:.2f}, 50/50 ${v_b:.2f}; 12-month target ${target:.2f} vs price ${price}")
print(f"Each 10 points of probability on the recovery path moves value by ${per10:.2f}")
print(f"Rating by majority: {max(set(votes), key=votes.count)} ({', '.join(votes)})")
json.dump({"stays": v_s, "recovers": v_r, "blended": v_b, "target": target, "votes": votes, "per10": per10},
          open(os.path.join(RESULTS, "scenario_summary.json"), "w"), indent=1)
