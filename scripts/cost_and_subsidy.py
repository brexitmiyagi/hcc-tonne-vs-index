# Two things about the cost line.
# 1) How much of cash cost moves with price: royalties and part of transport are priced off realizations.
#    A straight line through Q1 2025 - Q3 2026 (cash cost per ton vs net price per ton).
# 2) The 45X credit: 2.5% of eligible production costs, booked as a cut to cost of sales, 2026 to 2029.
from common import kpis, market, save

k, m = kpis(), market()
qs = ["Q1 2025", "Q2 2025", "Q3 2025", "Q4 2025", "Q1 2026", "Q2 2026", "Q3 2026"]
x = [float(k[q]["net_price_per_st"]) for q in qs]
y = [float(k[q]["cash_cost_per_st"]) for q in qs]
n = len(x)
mx, my = sum(x) / n, sum(y) / n
slope = sum((a - mx) * (b - my) for a, b in zip(x, y)) / sum((a - mx) ** 2 for a in x)
icpt = my - slope * mx
print(f"Cash cost per ton = {icpt:.1f} + {slope:.3f} x net price (Q1 2025 - Q3 2026, {n} quarters)")
print("This line is noisy: Blue Creek's ramp pulled cost down while prices rose, so I don't lean on the slope.")

e45 = {"Q1 2026": m["e45x_q1_2026_musd"], "Q2 2026": m["e45x_q2_2026_musd"], "Q3 2026": m["e45x_q3_2026_musd"]}
out = []
for q, v in e45.items():
    t = float(k[q]["tons_sold_kst"]) / 1000
    cm = float(k[q]["cash_margin_per_st"])
    per = v / t
    out.append([q, v, round(per, 2), cm, round(100 * per / cm, 1)])
    print(f"{q}: 45X ${v}m = ${per:.2f}/ton = {100*per/cm:.1f}% of the ${cm} cash margin")
tot = sum(e45.values())
print(f"Nine months: ${tot:.1f}m")
save("e45x_per_ton.csv", ["quarter", "e45x_musd", "per_short_ton", "cash_margin_per_st", "share_of_margin_pct"], out)

q3, q3ly = float(k["Q3 2026"]["cash_margin_per_st"]), float(k["Q3 2025"]["cash_margin_per_st"])
per3 = e45["Q3 2026"] / (float(k["Q3 2026"]["tons_sold_kst"]) / 1000)
inv = m["inventory_sale_price_drag_per_st"]
print(f"Q3 cash margin ${q3} vs ${q3ly} a year earlier; without 45X ${q3-per3:.2f}; "
      f"without 45X but adding back the inventory sale ${q3-per3+inv:.2f}")
