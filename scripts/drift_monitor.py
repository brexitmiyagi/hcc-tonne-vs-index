# Mine 7 productivity: clean short tons per underground hour, MSHA quarterly. Falling productivity shows up as cost
# before the 10-Q does. (Mine 7's realization tracker moved to mine7_reconcile.py; the earlier method here ignored
# the freight on Pacific sales and read far too low.)
from collections import defaultdict
import json
import os
from common import rows, save, RESULTS

prod = defaultdict(dict)
hours = {}
for r in rows("msha_production_by_mine.csv"):
    k = (int(r["year"]), int(r["quarter"]))
    prod[k][r["mine"]] = float(r["coal_production_st"])
    if r["mine"] == "Mine 7":
        hours[k] = float(r["underground_hours"])
out = []
pr = []
for k in sorted(hours):
    tph = prod[k]["Mine 7"] / hours[k]
    pr.append([f"{k[0]}Q{k[1]}", round(prod[k]["Mine 7"]), round(hours[k]), round(tph, 2)])
yearly = defaultdict(lambda: [0.0, 0.0])
for k in hours:
    yearly[k[0]][0] += prod[k]["Mine 7"]
    yearly[k[0]][1] += hours[k]
for y in sorted(yearly):
    print(f"Mine 7 {y}: {yearly[y][0]/yearly[y][1]:.2f} short tons per underground hour")
last4 = sorted(hours)[-4:]
prev4 = sorted(hours)[-8:-4]
t_last = sum(prod[k]["Mine 7"] for k in last4) / sum(hours[k] for k in last4)
t_prev = sum(prod[k]["Mine 7"] for k in prev4) / sum(hours[k] for k in prev4)
print(f"Last four quarters {t_last:.2f} vs the four before {t_prev:.2f} ({100*(t_last/t_prev-1):+.1f}%)")
save("mine7_productivity.csv", ["quarter", "clean_st", "underground_hours", "st_per_hour"], pr)
json.dump({"yearly_tph": {y: v[0] / v[1] for y, v in yearly.items()}, "tph_last4": t_last, "tph_prev4": t_prev},
          open(os.path.join(RESULTS, "drift_monitor.json"), "w"), indent=1)
