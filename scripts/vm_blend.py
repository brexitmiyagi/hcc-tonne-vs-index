# Mine 7's product quality as a blend of its reserve areas. The technical report gives volatile matter for two areas
# (Table 10-1, 2024 channel samples): North Central (Area 2) 24.14% and Northeast (Area 3) 20.61%, and 21.58% for
# 2024 vessel samples. If the 2024 product was a blend of those two, North Central was about a quarter of it.
# The other four areas (Northwest, Far North, South, Central: 24.7 of 49.1 Mt) have no published volatile matter.
# The report expects placement to move toward high-vol "as development and longwall mining continue in the North
# reserve area", so I bracket them: like the Northeast (low) or like North Central (high).
# Sequencing isn't public. Case A: the Northeast keeps its 2024 share of output until it runs out, and the rest comes
# from the other areas. Case B: all areas mined in proportion to reserves. Production by year from Table 13-1.
# Threshold: 23% volatile matter, roughly where low-vol placement gives way (my working line, not a market rule).
import json
import os
from common import rows, save, RESULTS

t = list(rows("mine7_trs_schedule.csv"))
prod = {int(r["year_or_area"]): float(r["value"]) for r in t if r["item"] == "clean_production"}
res = {r["year_or_area"]: float(r["value"]) for r in t if r["item"] == "reserves"}
vm = {r["year_or_area"]: float(r["value"]) for r in t if r["item"] == "volatile_matter"}
NE, NC, VES = vm["Area 3 Northeast channel 2024"], vm["Area 2 North Central channel 2024"], vm["2024 vessel samples"]
share_nc = (VES - NE) / (NC - NE)
min_low = (NC - 23.0) / (NC - NE)
other = sum(v for k, v in res.items() if k not in ("Area 2 North Central", "Area 3 Northeast"))
print(f"2024 product implies North Central at {share_nc:.0%} of the blend; staying under 23% needs at least {min_low:.0%} Northeast-type coal")
print(f"Reserves: Northeast {res['Area 3 Northeast']} Mt, North Central {res['Area 2 North Central']} Mt, four areas with no published quality {other:.2f} Mt")
out, result = [], {}
for other_vm, label in ((NE, "other areas like the Northeast"), (NC, "other areas like North Central")):
    # Case A
    ne_left, nc_left = res["Area 3 Northeast"], res["Area 2 North Central"]
    cross = None
    yrs = []
    for y in sorted(prod):
        q = prod[y]
        ne = min(ne_left, (1 - share_nc) * q)
        nc = min(nc_left, share_nc * q)
        ne_left -= ne
        nc_left -= nc
        rep = q - ne - nc                      # whatever the two sampled areas can't supply comes from the others
        v = (ne * NE + nc * NC + rep * other_vm) / q
        yrs.append((y, round(v, 2), round(ne_left, 2)))
        if cross is None and v > 23.0:
            cross = y
        out.append(["A", label, y, round(v, 2), round(ne_left, 2)])
    lom_b = (res["Area 3 Northeast"] * NE + res["Area 2 North Central"] * NC + other * other_vm) / (res["Area 3 Northeast"] + res["Area 2 North Central"] + other)
    result[label] = {"case_a_first_year_over_23": cross, "case_a_ne_gone": next((y for y, _, l in yrs if l <= 1e-9), None), "case_b_lom_vm": lom_b,
                     "case_a_path": yrs}
    print(f"{label}: case A product goes over 23% in {cross} (Northeast exhausted in {result[label]['case_a_ne_gone']});"
          f" case B life-of-mine average {lom_b:.2f}%")
    for y, v, l in yrs:
        print(f"    {y}: {v:.2f}% (Northeast left {l:.2f} Mt)")
save("vm_blend.csv", ["case", "other_areas", "year", "product_vm_pct", "northeast_left_mt"], out)
json.dump({"share_nc": share_nc, "min_low": min_low, "other_mt": other, "cases": result}, open(os.path.join(RESULTS, "vm_blend.json"), "w"), indent=1)
