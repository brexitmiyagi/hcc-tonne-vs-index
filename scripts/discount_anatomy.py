# Takes Warrior's discount to premium low-vol (PLV FOB Australia) apart without counting anything twice.
#
# Every ton is put in one bucket, each priced at the reference Warrior says it targets (10-Q):
#   Mine 7 premium low-vol  -> PLV FOB Australia ("in line with, or at a slight discount to")
#   High Vol A to the Atlantic -> East Coast High Vol A index, FOB Hampton Roads
#   High Vol A to the Pacific  -> sold CFR into Asia against "a variety of indices"; Warrior pays the
#                                 freight and it comes off net sales. Its netback is NOT disclosed, so it is
#                                 backed out as the number that makes the reported net price add up.
# Assumptions (stated, and tested below): Pacific tons are all High Vol A (Blue Creek is "primarily sold
# into Asia"); Mine 7 realizes PLV; Atlantic High Vol A realizes the East Coast index.
from common import rows, save

calls = {r["quarter"]: r for r in rows("index_prices_from_calls.csv")}
kp = {r["quarter"]: r for r in rows("quarterly_kpis.csv")}
PACIFIC = {"Q3 2025": 0.38, "Q3 2026": 0.55}     # 10-Q / call geographic mix (Asia)
ONE_OFF = {"Q3 2025": 0.0, "Q3 2026": 8.0}       # CFO: fixed-price surplus sale, about $8/t


def split(q, mine7_disc=0.0, pacific=None):
    plv, hva = float(calls[q]["plv_fob_aus_per_st"]), float(calls[q]["hva_east_coast_per_st"])
    h = float(calls[q]["hva_share_of_sales_pct"]) / 100
    p = PACIFIC[q] if pacific is None else pacific
    atl = h - p                                     # Atlantic High Vol A share
    net = float(kp[q]["net_price_per_st"])
    m7 = plv * (1 - mine7_disc)
    # net + one-off = (1-h)*m7 + atl*hva + p*x  ->  x = Pacific High Vol A netback per ton
    x = (net + ONE_OFF[q] - (1 - h) * m7 - atl * hva) / p
    parts = {
        "mine7_discount": (1 - h) * (plv - m7),
        "atlantic_hva_grade": atl * (plv - hva),
        "pacific_hva_grade": p * (plv - hva),
        "pacific_penalty": p * (hva - x),          # how far the Pacific netback sits under the East Coast index
        "one_off": ONE_OFF[q],
    }
    return plv, hva, net, h, p, atl, x, parts


out = []
for q in ("Q3 2025", "Q3 2026"):
    plv, hva, net, h, p, atl, x, parts = split(q)
    tot = sum(parts.values())
    print(f"{q}: PLV ${plv:.0f} - net ${net:.2f} = ${plv-net:.2f}; buckets: Mine 7 {1-h:.0%}, Atlantic HVA {atl:.0%}, Pacific HVA {p:.0%}")
    for k, v in parts.items():
        print(f"   {k:20s} ${v:6.2f}")
    print(f"   sum ${tot:.2f};  implied Pacific High Vol A netback ${x:.2f}/st = ${hva-x:.2f} under the East Coast index; "
          f"{100*x/plv:.0f}% of PLV")
    if q == "Q3 2026":
        lv = float(calls[q]["lvhcc_relativity_pct"]) / 100 * plv
        print(f"   vs Australian low-vol HCC FOB ${lv:.0f}: Pacific netback is {100*x/lv:.0f}% of it")
    out.append([q, plv, net, round(plv - net, 2)] + [round(v, 2) for v in parts.values()] + [round(x, 2)])
save("discount_anatomy.csv", ["quarter", "plv", "net", "discount", "mine7_discount", "atlantic_hva_grade",
                              "pacific_hva_grade", "pacific_penalty", "one_off", "pacific_hva_netback"], out)

print("\nSensitivity, Q3 2026 Pacific netback:")
sens = []
for d in (0.0, 0.03, 0.05):
    for p in (0.45, 0.50, 0.55):
        x = split("Q3 2026", d, p)[6]
        sens.append([d, p, round(x, 2)])
        print(f"   Mine 7 at {100*(1-d):.0f}% of PLV, Pacific HVA share {p:.0%}: netback ${x:.2f}, ${155-x:.2f} under the index")
save("pacific_netback_sensitivity.csv", ["mine7_discount", "pacific_hva_share", "pacific_netback"], sens)

# published freight, like for like (same table, same date, same vessel class)
fr = {r["route"]: r for r in rows("freight_to_india.csv")}
q_ = float(fr["Queensland to east coast India"]["usd_per_t"]); us = float(fr["US east coast to Kandla (India)"]["usd_per_t"])
print(f"\nMetal Expert 25 Jul 2025, Panamax: US east coast to India ${us:.0f} vs Queensland to India ${q_:.0f} -> ${us-q_:.0f}/t")
print(f"Argus 20 Apr 2026, Capesize US east coast to east coast India ${float(fr['US east coast to east coast India']['usd_per_t']):.2f}")

# Mobile district
d = {r["quarter"]: r for r in rows("eia_mobile_district_quarterly.csv")}
share = {k: 100 * float(v["mobile_al_met_exports_st"]) / float(v["us_met_exports_st"]) for k, v in d.items()}
best = max(share, key=share.get)
print(f"\nMobile share of US met exports: record {share[best]:.1f}% in {best}; 2016-2024 range "
      f"{min(v for k,v in share.items() if k < '2025'):.1f}%-{max(v for k,v in share.items() if k < '2025'):.1f}%")
top_vol = max(d, key=lambda k: float(d[k]["mobile_al_met_exports_st"]))
print(f"Highest Mobile quarter: {top_vol} at {float(d[top_vol]['mobile_al_met_exports_st']):,.0f} st")
h = {r["period"]: r for r in rows("eia_mobile_district.csv")}
dm = float(h["H1 2026"]["mobile_al_met_exports_st"]) - float(h["H1 2025"]["mobile_al_met_exports_st"])
du = float(h["H1 2026"]["all_us_met_exports_st"]) - float(h["H1 2025"]["all_us_met_exports_st"])
print(f"H1 2026 vs H1 2025: Mobile +{dm:,.0f} st of US +{du:,.0f} st = {100*dm/du:.0f}% of the growth")
save("mobile_share.csv", ["quarter", "mobile_share_pct"], [[k, round(v, 1)] for k, v in sorted(share.items())])

# same tier, different passport: US High Vol A vs Australian low-vol HCC relativity
print("\nRelativity to PLV, US East Coast High Vol A vs Australian low-vol HCC:")
rel = []
for q, r in calls.items():
    if r["hva_relativity_pct"] and r["lvhcc_relativity_pct"]:
        rel.append([q, int(r["hva_relativity_pct"]), int(r["lvhcc_relativity_pct"])])
        print(f"   {q}: HVA {r['hva_relativity_pct']}%  LV HCC {r['lvhcc_relativity_pct']}%")
save("hva_vs_lvhcc_relativity.csv", ["quarter", "us_hva_pct", "aus_lvhcc_pct"], rel)
