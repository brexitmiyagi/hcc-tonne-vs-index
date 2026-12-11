# Quarterly US met coal output by grade, from MSHA's mine-level production file (MinesProdQuarterly, filed
# quarterly, so this ledger updates quarterly, not monthly). Same 46 mines and grade labels as
# met_supply_by_grade.py. Raw production, not sales. To refresh: download the new MinesProdQuarterly.zip from
# MSHA's open government data page, rebuild data/msha_met_mines_quarterly.csv for these mine IDs, rerun.
from collections import defaultdict
from common import rows, save

q = defaultdict(lambda: defaultdict(float))
m7 = defaultdict(float)
for r in rows("msha_met_mines_quarterly.csv"):
    k = (int(r["year"]), int(r["quarter"]))
    q[k][r["grade"]] += float(r["coal_production_st"])
    if r["mine_id"] == "0101401":
        m7[k] += float(r["coal_production_st"])
G = ["low-vol", "low or mid-vol", "high-vol", "not classified"]
out = []
for k in sorted(q):
    low = q[k]["low-vol"]
    tot = sum(q[k].values())
    out.append([f"{k[0]}Q{k[1]}"] + [round(q[k][g] / 1e6, 2) for g in G] + [round(m7[k] / 1e6, 2), round(m7[k] / low, 3) if low else ""])
    print(f"{k[0]}Q{k[1]}: low-vol {low/1e6:.2f} Mst ({low/tot:.0%} of {tot/1e6:.2f}), Mine 7 {m7[k]/low:.0%} of low-vol")
first, last = sorted(q)[0], sorted(q)[-1]
worst = {k: (q[k]["low-vol"] + q[k]["not classified"]) for k in q}
unc = sum(q[k]["not classified"] for k in sorted(q)[-4:]) / 1e6
tot4 = sum(sum(q[k].values()) for k in sorted(q)[-4:]) / 1e6
print(f"Worst case, every unclassified mine counted as low-vol: {worst[first]/1e6:.2f} Mst in {first[0]}Q{first[1]},"
      f" {worst[last]/1e6:.2f} Mst in {last[0]}Q{last[1]}; range {min(worst.values())/1e6:.2f}-{max(worst.values())/1e6:.2f}."
      f" Unclassified mines made {unc:.2f} Mst of {tot4:.2f} over the last four quarters ({unc/tot4:.0%})")
import json, os  # noqa: E402,E401
from common import RESULTS  # noqa: E402
json.dump({"worst_first": worst[first] / 1e6, "worst_last": worst[last] / 1e6, "worst_min": min(worst.values()) / 1e6,
           "worst_max": max(worst.values()) / 1e6, "unc4": unc, "tot4": tot4}, open(os.path.join(RESULTS, "lowvol_ledger.json"), "w"), indent=1)
save("lowvol_ledger.csv", ["quarter"] + [g.replace(" ", "_") + "_mst" for g in G] + ["mine7_mst", "mine7_share_of_lowvol"], out)
