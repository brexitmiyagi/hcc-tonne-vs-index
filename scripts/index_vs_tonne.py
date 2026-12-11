# The benchmark against Warrior's own tonne, quarter by quarter, all in short tons.
# PLV and HVA are what management read out on each call. Net price is from the releases.
from common import kpis, indices, num, save

k = kpis()
ix = indices()
out = []
for q, r in ix.items():
    plv = num(r["plv_fob_aus_per_st"])
    hva = num(r["hva_east_coast_per_st"])
    net = num(k[q]["net_price_per_st"]) if q in k else None
    rel = round(100 * hva / plv, 1) if hva else None
    cap = round(100 * net / plv, 1) if net else None
    spread = round(plv - hva, 1) if hva else None
    out.append([q, plv, hva, rel, spread, net, cap])
    print(f"{q}: PLV ${plv:.0f}  HVA {hva if hva else '-'}  HVA/PLV {rel if rel else '-'}%  "
          f"PLV-HVA spread {spread if spread else '-'}  Warrior net ${net}  net/PLV {cap}%")

save("index_vs_tonne.csv",
     ["quarter", "plv_per_st", "hva_per_st", "hva_over_plv_pct", "plv_minus_hva_per_st", "warrior_net_per_st", "warrior_net_over_plv_pct"],
     out)

a, b = ix["Q3 2025"], ix["Q3 2026"]
p0, p1 = float(a["plv_fob_aus_per_st"]), float(b["plv_fob_aus_per_st"])
h0, h1 = float(a["hva_east_coast_per_st"]), float(b["hva_east_coast_per_st"])
n0, n1 = float(k["Q3 2025"]["net_price_per_st"]), float(k["Q3 2026"]["net_price_per_st"])
print()
print(f"Q3 2025 to Q3 2026: PLV +${p1-p0:.0f} (+{100*(p1/p0-1):.1f}%), HVA +${h1-h0:.0f} (+{100*(h1/h0-1):.1f}%), "
      f"Warrior net +${n1-n0:.2f} (+{100*(n1/n0-1):.1f}%)")
print(f"Share of the PLV move that reached Warrior's net price: {100*(n1-n0)/(p1-p0):.0f}%")
q2 = ix["Q2 2025"]
print(f"HVA in Q2 2025 ${float(q2['hva_east_coast_per_st']):.0f} vs Q3 2026 ${h1:.0f}; PLV ${float(q2['plv_fob_aus_per_st']):.0f} vs ${p1:.0f}")
