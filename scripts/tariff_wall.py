# Where US met coal went after China's February 2025 tariff, and what it has earned against PLV since.
# EIA's Quarterly Coal Report gives tons and the average f.a.s. export price per short ton by destination.
# PLV is the quarterly average in short tons: call read-outs where given, otherwise the 10-Q figure converted.
import os
from common import rows, num, save, ST_PER_MT

exp = {r["quarter"]: r for r in rows("eia_us_met_coal_exports.csv")}
calls = {r["quarter"]: r for r in rows("index_prices_from_calls.csv")}
kp = {r["quarter"]: r for r in rows("quarterly_kpis.csv")}

def plv_st(q):
    y, qq = q.split()
    q = f"{qq} {y}"  # EIA file says "2024 Q1", my other files say "Q1 2024"
    if q in calls and calls[q]["plv_fob_aus_per_st"]:
        return float(calls[q]["plv_fob_aus_per_st"])
    if q in kp and kp[q]["plv_avg_per_mt"]:
        return float(kp[q]["plv_avg_per_mt"]) * ST_PER_MT
    return None

print("China's share of US met coal exports, by quarter (short tons)")
share = []
for q, r in exp.items():
    t, c = float(r["us_met_exports_st"]), float(r["to_china_st"])
    share.append({"quarter": q, "us_met_exports_st": int(t), "to_china_st": int(c), "china_share_pct": round(100 * c / t, 1)})
for s in share:
    if s["quarter"] >= "2023":
        print(f"  {s['quarter']}: {s['to_china_st']:>10,} of {s['us_met_exports_st']:>11,}  = {s['china_share_pct']}%")
save("china_share_of_us_met_exports.csv", list(share[0]), [list(x.values()) for x in share])

y2024 = sum(float(exp[f"2024 Q{i}"]["to_china_st"]) for i in range(1, 5))
y2024_all = sum(float(exp[f"2024 Q{i}"]["us_met_exports_st"]) for i in range(1, 5))
y2025 = sum(float(exp[f"2025 Q{i}"]["to_china_st"]) for i in range(1, 5))
print(f"\n2024: {y2024:,.0f} st to China ({100*y2024/y2024_all:.1f}% of US met exports); 2025: {y2025:,.0f} st")
deal_st = 10_000_000 / ST_PER_MT
print(f"White House floor of 10 million metric tons = {deal_st:,.0f} short tons, {deal_st/y2024:.2f}x what China took in 2024")

print("\nAverage US met coal export price vs PLV (both $/short ton)")
rel = []
for q, r in exp.items():
    p = plv_st(q)
    if p and r["avg_export_price_fas_per_st"]:
        px = float(r["avg_export_price_fas_per_st"])
        k = q.split()[1] + " " + q.split()[0]
        hva = calls[k]["hva_relativity_pct"] if k in calls else ""
        rel.append({"quarter": q, "us_export_price_st": px, "plv_st": round(p, 2), "us_over_plv_pct": round(100 * px / p, 1), "hva_relativity_pct": hva})
        print(f"  {q}: US ${px:.2f} vs PLV ${p:.2f} = {100*px/p:.1f}%   (HVA/PLV from calls: {hva or 'n/a'})")
save("us_export_price_vs_plv.csv", list(rel[0]), [list(x.values()) for x in rel])

m = {r["period"]: r for r in rows("eia_mobile_district.csv")}
mob = float(m["H1 2026"]["mobile_al_met_exports_st"]) / float(m["H1 2025"]["mobile_al_met_exports_st"]) - 1
allus = float(m["H1 2026"]["all_us_met_exports_st"]) / float(m["H1 2025"]["all_us_met_exports_st"]) - 1
w26 = sum(float(kp[f"Q{i} 2026"]["tons_sold_kst"]) for i in (1, 2)) * 1000
w25 = sum(float(kp[f"Q{i} 2025"]["tons_sold_kst"]) for i in (1, 2)) * 1000
print(f"\nMobile, AL met exports H1 2026 vs H1 2025: {100*mob:+.1f}% (all US {100*allus:+.1f}%)")
print(f"Warrior tons sold H1 2026 {w26:,.0f} vs H1 2025 {w25:,.0f}: {100*(w26/w25-1):+.1f}%; Mobile H1 2026 {float(m['H1 2026']['mobile_al_met_exports_st']):,.0f}")

d = {r["destination"]: float(r["avg_export_price_fas_per_st_2024"]) for r in rows("eia_2024_price_by_destination.csv")}
print(f"\n2024 average price, US met coal to China ${d['China']:.2f} vs all destinations ${d['All US met coal']:.2f} "
      f"({100*d['China']/d['All US met coal']:.0f}%); India ${d['India']:.2f}, Japan ${d['Japan']:.2f}")

# What the share price says about the odds of the wall coming down.
# Recovery case: High Vol A back to the average US-export-to-PLV ratio from Q1 2024 to Q3 2025, before the China rally.
pre = [x["us_over_plv_pct"] for x in rel if x["quarter"] <= "2025 Q3"]
target = round(sum(pre) / len(pre))
import csv
from common import RESULTS, market
with open(os.path.join(RESULTS, "value_vs_relativity.csv")) as f:
    v = {int(r["hva_relativity_pct"]): float(r["value_per_share_at_capm"]) for r in csv.DictReader(f)}
price = market()["price_close_2026_12_10"]
p = (price - v[69]) / (v[target] - v[69])
print(f"\nPre-rally average US export price / PLV, Q1 2024 to Q3 2025: {sum(pre)/len(pre):.1f}% -> recovery case {target}%")
print(f"Value at 69% ${v[69]:.2f}, at {target}% ${v[target]:.2f}; price ${price:.2f} implies {100*p:.0f}% odds of the recovery case")

a = {r["category"]: float(r["realization_per_ton"]) for r in rows("peer_alpha_q3_2026.csv")}
ai, ao = a["Export - Australian indexed"], a["Export - other pricing mechanisms"]
print(f"\nAlpha Q3 2026: Australian-indexed exports ${ai:.2f}/t vs other pricing ${ao:.2f}/t = {100*ao/ai:.0f}%")

# The size of the wall in dollars. China levies duty on the landed (CIF) value, so duty on the FOB index price is a floor.
calls_q3 = calls["Q3 2026"]
hva, plv = float(calls_q3["hva_east_coast_per_st"]), float(calls_q3["plv_fob_aus_per_st"])
duty_floor = 0.28 * hva
print(f"\n28% duty on a High Vol A cargo at the Q3 index (${hva:.0f}/st), before freight: at least ${duty_floor:.2f}/st")
print(f"Q3 gap PLV minus HVA: ${plv-hva:.0f}/st; duty floor covers {100*duty_floor/(plv-hva):.0f}% of it")
cfr_china = 243.0  # CEO, Q3 2026 call: PLV CFR China averaged $243 in Q3
print(f"PLV CFR China ${cfr_china:.0f} vs FOB Australia ${plv:.0f}: Chinese buyers paid ${cfr_china-plv:.0f} over the benchmark")

lines = rows("china_import_list_coal_lines.csv")
ck = [r for r in lines if r["china_tariff_line"] == "27011210"][0]
print(f"China Import List no. {ck['list_no']}: {ck['china_tariff_line']} {ck['description']}")

# If you think the cut has even odds, this is the blended value
print(f"50/50 blend of ${v[69]:.2f} and ${v[target]:.2f}: ${0.5*v[69]+0.5*v[target]:.2f}")

# All US coal to China, met plus steam, and what the 10 Mt pledge means against it
yr = {r["year"]: r for r in rows("eia_us_coal_to_china_annual.csv")}
t24 = float(yr["2024"]["met_to_china_st"]) + float(yr["2024"]["steam_to_china_st"])
t25 = float(yr["2025"]["met_to_china_st"]) + float(yr["2025"]["steam_to_china_st"])
print(f"\nAll US coal to China: 2024 {t24:,.0f} st ({t24*ST_PER_MT/1e6:.1f} Mt), 2025 {t25:,.0f} st, change {100*(t25/t24-1):.1f}%")
print(f"Coking share of 2024 US coal to China: {100*float(yr['2024']['met_to_china_st'])/t24:.0f}%")
print(f"10 Mt pledge = {100*10e6/(t24*ST_PER_MT):.0f}% of 2024 tonnage")

# Ceiling: if the duty fell from 28% to China's 3% base rate and every dollar went into the High Vol A price
saving = (0.28 - 0.03) * hva
ceil_rel = round(100 * (hva + saving) / plv)
print(f"Duty at 3% instead of 28% on a ${hva:.0f} cargo saves ${saving:.2f}/st -> ceiling relativity {ceil_rel}% -> value ${v[ceil_rel]:.2f}")
