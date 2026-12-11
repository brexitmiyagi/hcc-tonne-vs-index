# How much of the Mobile customs district's met coal exports is Warrior? Warrior's tons sold each quarter
# (its releases) against EIA's Mobile met coal exports (Table 15). Warrior sells almost all of its coal for export
# and ships through Mobile, but by rail and barge it can also load elsewhere, so this is a share, not a tie.
from common import rows, save

mob = {r["quarter"]: float(r["mobile_al_met_exports_st"]) for r in rows("eia_mobile_district_quarterly.csv")}
kp = {r["quarter"]: float(r["tons_sold_kst"]) * 1000 for r in rows("quarterly_kpis.csv")}
out = []
for q, v in kp.items():
    y, n = q.split()[1], q.split()[0]
    k = f"{y} {n}"
    if k in mob and y >= "2024":
        out.append([k, round(v), round(mob[k]), round(100 * v / mob[k], 1)])
        print(f"{k}: Warrior sold {v:,.0f} st; Mobile met exports {mob[k]:,.0f} st; Warrior = {100*v/mob[k]:.0f}%")
save("warrior_share_of_mobile.csv", ["quarter", "warrior_tons_sold", "mobile_met_exports", "warrior_pct"], out)
