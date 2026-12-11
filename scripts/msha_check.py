# What each mine actually produced, from MSHA's quarterly production file (underground subunit, short tons).
# MSHA mine IDs: Mine No. 4 0101247, Mine No. 7 0101401, Blue Creek Mine No. 1 0103448.
# Checks: the three mines add up to Warrior's reported 2025 production, Mine 7's Q3 2026 drop matches the
# 309,000 tons the CFO gave on the Q3 call, and the run rates the valuation uses.
import json
import os
from common import rows, save, RESULTS

d = rows("msha_production_by_mine.csv")
act = {r["item"]: float(r["value"]) for r in rows("actuals_2025.csv")}
q = {(r["mine"], int(r["year"]), int(r["quarter"])): (float(r["coal_production_st"]), float(r["underground_hours"])) for r in d}
mines = ["Mine 7", "Mine 4", "Blue Creek"]

out = []
for y in range(2022, 2027):
    line = [y]
    for mn in mines:
        line.append(round(sum(v[0] for k, v in q.items() if k[0] == mn and k[1] == y)))
    out.append(line + [sum(line[1:])])
    print(f"{y}{' (Q1-Q3)' if y == 2026 else ''}: " + ", ".join(f"{mn} {v:,.0f}" for mn, v in zip(mines, line[1:])) + f"; total {sum(line[1:]):,.0f} st")
save("msha_annual_by_mine.csv", ["year", "mine7_st", "mine4_st", "blue_creek_st", "total_st"], out)

tot25 = out[3][4]
print(f"\n2025 MSHA total {tot25:,.0f} st vs Warrior's reported production {act['tons_produced_kst']*1000:,.0f} st"
      f" ({100*(tot25/(act['tons_produced_kst']*1000)-1):+.2f}%)")
drop = q[("Mine 7", 2026, 2)][0] - q[("Mine 7", 2026, 3)][0]
print(f"Mine 7 Q2 to Q3 2026: {q[('Mine 7', 2026, 2)][0]:,.0f} -> {q[('Mine 7', 2026, 3)][0]:,.0f} st, down {drop:,.0f}"
      f" ({100*drop/q[('Mine 7', 2026, 2)][0]:.1f}%); the CFO said 309,000 tons, 22%")

rates = {}
for mn in mines:
    nine = sum(q[(mn, 2026, k)][0] for k in (1, 2, 3))
    last4 = sum(q[k][0] for k in [(mn, 2025, 4), (mn, 2026, 1), (mn, 2026, 2), (mn, 2026, 3)])
    rates[mn] = {"annualized_9m_2026": nine * 4 / 3 / 1e6, "last_four_quarters": last4 / 1e6}
    print(f"{mn}: 9M 2026 annualized {nine*4/3/1e6:.2f}m st; last four quarters {last4/1e6:.2f}m st")

print("\nTons per underground hour (productivity):")
prod = []
for mn in mines:
    for y in (2024, 2025, 2026):
        t = sum(v[0] for k, v in q.items() if k[0] == mn and k[1] == y)
        h = sum(v[1] for k, v in q.items() if k[0] == mn and k[1] == y)
        if h:
            prod.append([mn, y, round(t / h, 2)])
            print(f"  {mn} {y}: {t/h:.2f}")
save("msha_productivity.csv", ["mine", "year", "st_per_underground_hour"], prod)
json.dump({"annual": out, "total_2025": tot25, "m7_drop_q3_2026": drop, "rates": rates, "productivity": prod},
          open(os.path.join(RESULTS, "msha_summary.json"), "w"), indent=1)
