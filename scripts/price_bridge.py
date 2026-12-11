# Splits the Q3 2025 -> Q3 2026 change in Warrior's net price per short ton into
# (1) the index moves at last year's mix, (2) the shift to High Vol A, (3) what Warrior kept of its
# own mix-weighted index (freight, demurrage, quality, and the one-off fixed-price inventory sale).
from common import kpis, indices, market, save

k, ix, m = kpis(), indices(), market()


def basket(q):
    r = ix[q]
    hva_share = float(r["hva_share_of_sales_pct"]) / 100
    plv, hva = float(r["plv_fob_aus_per_st"]), float(r["hva_east_coast_per_st"])
    return hva_share, plv, hva, (1 - hva_share) * plv + hva_share * hva


s0, p0, h0, b0 = basket("Q3 2025")
s1, p1, h1, b1 = basket("Q3 2026")
n0 = float(k["Q3 2025"]["net_price_per_st"])
n1 = float(k["Q3 2026"]["net_price_per_st"])
c0, c1 = n0 / b0, n1 / b1

index_effect = c0 * ((1 - s0) * (p1 - p0) + s0 * (h1 - h0))
mix_effect = c0 * ((1 - s1) * p1 + s1 * h1 - ((1 - s0) * p1 + s0 * h1))
capture_effect = (c1 - c0) * b1
inv = m["inventory_sale_price_drag_per_st"]

print(f"Mix-weighted index: Q3 2025 ${b0:.1f}, Q3 2026 ${b1:.1f} per short ton")
print(f"Warrior kept {100*c0:.1f}% of it in Q3 2025 and {100*c1:.1f}% in Q3 2026 "
      f"({100*(n1+inv)/b1:.1f}% without the inventory sale)")
print(f"Index moves at last year's mix: +${index_effect:.1f}")
print(f"Shift to High Vol A ({100*s0:.0f}% -> {100*s1:.0f}%): {mix_effect:+.1f}")
print(f"Lower capture: {capture_effect:+.1f} (of which the fixed-price inventory sale about -{inv:.0f})")
print(f"Sum {index_effect+mix_effect+capture_effect:+.1f} vs actual {n1-n0:+.2f}")
print(f"If the 25 points of extra High Vol A had been premium low-vol at Q3 2026 prices: "
      f"+${(s1-s0)*(p1-h1)*c0:.1f} per ton across all {float(k['Q3 2026']['tons_sold_kst'])/1000:.2f}m tons sold")
save("price_bridge.csv", ["step", "usd_per_short_ton"],
     [["Q3 2025 net price", n0], ["index moves at old mix", round(index_effect, 2)],
      ["shift to High Vol A", round(mix_effect, 2)], ["lower capture incl. inventory sale", round(capture_effect, 2)],
      ["Q3 2026 net price", n1]])
