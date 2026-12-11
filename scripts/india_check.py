# India's own customs data for coking coal (ITC-HS 27011910), landed (CIF) $ per metric ton by origin.
# Used to cross-check the backed-out Pacific netback in discount_anatomy.py.
from common import rows, save, ST_PER_MT

d = rows("india_coking_coal_imports.csv")
Q = {"Q1": (1, 2, 3), "Q2": (4, 5, 6), "Q3": (7, 8, 9)}
out = {}
for y in (2025, 2026):
    for q, ms in Q.items():
        for o in ("US", "AU", "RU"):
            sel = [r for r in d if int(r["year"]) == y and int(r["month"]) in ms and r["origin"] == o]
            v = sum(float(r["value_usd_m"]) for r in sel) * 1e6
            t = sum(float(r["quantity_kg"]) for r in sel) / 1000
            out[(y, q, o)] = (v / t, t)
res = []
for y in (2025, 2026):
    for q in Q:
        us, au, ru = (out[(y, q, o)][0] for o in ("US", "AU", "RU"))
        res.append([f"{q} {y}", round(us, 1), round(au, 1), round(ru, 1), round(100 * us / au, 1), round(us * ST_PER_MT, 1)])
        print(f"{q} {y}: landed $/mt  US {us:6.1f}  Australia {au:6.1f}  Russia {ru:6.1f}   US/Australia {100*us/au:4.1f}%   US in $/st {us*ST_PER_MT:6.1f}")
save("india_landed_prices.csv", ["quarter", "us_cif_per_mt", "au_cif_per_mt", "ru_cif_per_mt", "us_over_au_pct", "us_cif_per_st"], res)

us25, us26 = out[(2025, "Q3", "US")][0], out[(2026, "Q3", "US")][0]
print(f"\nUS coking coal landed in India, Q3 2025 -> Q3 2026: {100*(us26/us25-1):+.1f}%")
print("Compare: East Coast High Vol A index $141 -> $155 (+9.9%); Warrior net price +5.7%;"
      " backed-out Pacific netback $90.00 -> $108.02 (+20.0%)")
print(f"Gap, US landed in India (Q3 2026, $/st) minus Pacific netback: ${us26*ST_PER_MT - 108.02:.1f}")
print(f"Gap a year earlier: ${us25*ST_PER_MT - 90.00:.1f}")
