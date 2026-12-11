# What the brokers' long-term coking coal number has done over ten years, from KPMG's survey archive.
# Each edition's long-term median is in that year's real dollars; I restate it in 2026 dollars at 2.11% a year
# (today's breakeven, a simplification). Then I set the annual prices I could verify from the Australian
# government against the long-term number a reader had in hand beforehand. 2016-2020 and 2022-2023 annual
# averages are missing because I couldn't find them in a primary source. 2018-2020 are derived from Warrior's
# own net price and stated realization of the index, so treat them as approximate.
import os
import json
from common import rows, save, RESULTS

INFL = 0.0211
act = {int(r["year"]): float(r["nominal_usd_mt"]) for r in rows("hcc_actuals.csv")}
out = []
for r in rows("broker_lt_archive.csv"):
    lt26 = float(r["lt_median_real"]) * (1 + INFL) ** (2026 - int(r["real_base_year"]))
    out.append([r["edition"], float(r["lt_median_real"]), int(r["real_base_year"]), round(lt26, 1)])
    print(f"{r['edition']}: long-term median ${float(r['lt_median_real']):.1f} ({r['real_base_year']} dollars), ${lt26:.0f} in 2026 dollars")
early = [o[3] for o in out[:4]]
late = [o[3] for o in out[4:]]
print(f"2016-2021 editions: ${min(early):.0f}-${max(early):.0f} in 2026 dollars; 2024-2026 editions: ${min(late):.0f}-${max(late):.0f}")
lt21 = out[3][3]
real = {y: v * (1 + INFL) ** (2026 - y) for y, v in act.items()}
beat = all(v > lt21 for y, v in real.items() if y >= 2021)
print("Annual prices in 2026 dollars (2018-2020 derived from Warrior's net price and realization): "
      + ", ".join(f"{y} ${v:.0f}" for y, v in real.items()))
print(f"Every year from 2021 above the Dec 2020/Jan 2021 long-term median (${lt21:.0f}): {beat}")
below = [y for y, v in real.items() if v < max(early)]
print(f"Years below the top of the 2016-2021 editions' range (${max(early):.0f}): {below}")
save("broker_track_record.csv", ["edition", "lt_median_real", "base_year", "lt_2026_dollars"], out)
json.dump({"early": [min(early), max(early)], "late": [min(late), max(late)], "lt21": lt21, "real": real, "beat": beat, "below": below},
          open(os.path.join(RESULTS, "broker_track_record.json"), "w"), indent=1)
