# Checks that the numbers quoted in the post still come out of the data and the other scripts.
# Run the other scripts first so results/ is fresh. Fails loudly if anything drifts.
import csv
import json
import os
from common import RESULTS, rows

def res(name):
    with open(os.path.join(RESULTS, name)) as f:
        return list(csv.DictReader(f))

k = {r["quarter"]: r for r in rows("quarterly_kpis.csv")}
q3, q3ly = k["Q3 2026"], k["Q3 2025"]

# cash margin = net price - cash cost, every quarter, to the cent
for q, r in k.items():
    assert abs(float(r["net_price_per_st"]) - float(r["cash_cost_per_st"]) - float(r["cash_margin_per_st"])) < 0.015, q

# headline: net price +$7.69 (+5.7%), and about 13% of the PLV move ($166 -> $225)
dnet = float(q3["net_price_per_st"]) - float(q3ly["net_price_per_st"])
assert round(dnet, 2) == 7.69
assert round(dnet / float(q3ly["net_price_per_st"]) * 100, 1) == 5.7
assert round(dnet / (225 - 166) * 100) == 13

# bridge pieces add back to the actual change
b = {r["step"]: float(r["usd_per_short_ton"]) for r in res("price_bridge.csv")}
pieces = b["index moves at old mix"] + b["shift to High Vol A"] + b["lower capture incl. inventory sale"]
assert abs(pieces - dnet) < 0.1, pieces
assert round(b["index moves at old mix"], 1) == 34.7 and round(b["shift to High Vol A"], 1) == -15.3

# 45X per ton in Q3
e = {r["quarter"]: r for r in res("e45x_per_ton.csv")}
assert e["Q3 2026"]["per_short_ton"] == "3.09" and e["Q3 2026"]["share_of_margin_pct"] == "8.0"

# valuation
v = json.load(open(os.path.join(RESULTS, "valuation_summary.json")))
assert round(v["capm"] * 100, 2) == 8.30
assert round(v["value_capm_base"], 2) == 61.64
assert round(v["target"], 2) == 66.43
assert round(v["relativity_priced_in"] * 100, 1) == 76.8
assert v["votes"]["today (69%)"] == ["HOLD", "SELL", "HOLD"]

print("tieout ok: every number checked here matches the post")

# tariff wall numbers (run tariff_wall.py first)
sh = {r["quarter"]: r for r in res("china_share_of_us_met_exports.csv")}
assert sh["2024 Q1"]["china_share_pct"] == "11.9" and sh["2024 Q4"]["china_share_pct"] == "18.2"
assert sh["2025 Q1"]["china_share_pct"] == "7.2" and sh["2025 Q2"]["to_china_st"] == "49"
assert sh["2025 Q3"]["to_china_st"] == "0" and sh["2025 Q4"]["to_china_st"] == "0"
assert sh["2021 Q3"]["china_share_pct"] == "32.7"
h1 = sum(float(sh[q]["to_china_st"]) for q in ("2026 Q1", "2026 Q2")) / sum(float(sh[q]["us_met_exports_st"]) for q in ("2026 Q1", "2026 Q2"))
assert round(100 * h1, 1) == 0.6
y24 = sum(float(sh[f"2024 Q{i}"]["to_china_st"]) for i in range(1, 5))
assert round(y24 / 1e6, 1) == 8.8 and round(10e6 / 0.907185 / y24, 2) == 1.25
u = {r["quarter"]: float(r["us_over_plv_pct"]) for r in res("us_export_price_vs_plv.csv")}
assert u["2026 Q1"] == 65.1 and u["2026 Q2"] == 65.7 and min(u.values()) == 65.1
pre = [v for q, v in u.items() if q <= "2025 Q3"]
assert round(sum(pre) / len(pre), 1) == 78.7 and min(pre) == 73.6 and max(pre) == 83.9
rv = {}
with open(os.path.join(RESULTS, "value_vs_relativity.csv")) as f:
    for r in csv.DictReader(f):
        rv[int(r["hva_relativity_pct"])] = float(r["value_per_share_at_capm"])
assert rv[79] == 84.61
assert round(100 * (79.09 - rv[69]) / (rv[79] - rv[69])) == 76
print("tieout ok: tariff-wall numbers match too")

# wall size and the import list
assert round(0.28 * 155, 1) == 43.4 and round(100 * 0.28 * 155 / (225 - 155)) == 62
lst = {r["list_no"]: r for r in rows("china_import_list_coal_lines.csv")}
assert lst["1229"]["china_tariff_line"] == "27011210" and "coking" in lst["1229"]["description"]
print("tieout ok: wall size and import list line match")
yr = {r["year"]: r for r in rows("eia_us_coal_to_china_annual.csv")}
t24 = sum(float(yr["2024"][k]) for k in ("met_to_china_st", "steam_to_china_st"))
t25 = sum(float(yr["2025"][k]) for k in ("met_to_china_st", "steam_to_china_st"))
assert round(100 * (1 - t25 / t24)) == 92  # National Coal Council: China cut US coal purchases 92% in 2025
assert round(t24 / 1e6, 1) == 13.1 and round(100 * 8791786 / t24) == 67
assert rv[86] == 100.7
print("tieout ok: 92% cross-check, pledge share and ceiling match")

# discount anatomy (run discount_anatomy.py first)
an = {r["quarter"]: r for r in res("discount_anatomy.csv")}
a26, a25 = an["Q3 2026"], an["Q3 2025"]
assert float(a26["discount"]) == 81.44
assert float(a26["atlantic_hva_grade"]) == 9.1 and float(a26["pacific_hva_grade"]) == 38.5
assert float(a26["pacific_penalty"]) == 25.84 and float(a26["one_off"]) == 8.0
parts = sum(float(a26[k]) for k in ("mine7_discount", "atlantic_hva_grade", "pacific_hva_grade", "pacific_penalty", "one_off"))
assert abs(parts - 81.44) < 0.01
assert float(a26["pacific_hva_netback"]) == 108.02 and float(a25["pacific_hva_netback"]) == 90.0
assert round(108.02 / 192 * 100) == 56
sens = [float(r["pacific_netback"]) for r in res("pacific_netback_sensitivity.csv")]
assert round(min(sens)) == 98 and round(max(sens)) == 115
gaps = [155 - x for x in sens]
assert round(min(gaps)) == 40 and round(max(gaps)) == 57
ms = {r["quarter"]: float(r["mobile_share_pct"]) for r in res("mobile_share.csv")}
assert ms["2026 Q2"] == 30.2 and max(v for k, v in ms.items() if k < "2025") == 23.1 and min(v for k, v in ms.items() if k < "2025") == 11.7
assert round(100 * 2709849 / 3263556) == 83
assert round(100 * (3490 / 2355 - 1)) == 48
print("tieout ok: discount anatomy, Pacific netback range and Mobile numbers match")

# scenario valuation (run scenario_valuation.py first)
sc = json.load(open(os.path.join(RESULTS, "scenario_summary.json")))
assert round(sc["stays"], 2) == 61.64 and round(sc["recovers"], 2) == 81.06 and round(sc["blended"], 2) == 71.35
assert round(sc["target"], 2) == 76.95 and sc["votes"] == ["HOLD", "SELL", "HOLD"] and round(sc["per10"], 2) == 1.94
g = {r["rate_basis"]: r for r in res("scenario_grid.csv")}
assert float(g["CAPM"]["value_at_rate_minus_5"]) == 101.04 and float(g["price-implied"]["rate_pct"]) == 6.63
print("tieout ok: scenario valuation matches")

# India cross-check and model (run india_check.py and model_and_scenarios.py first)
ind = {r["quarter"]: r for r in res("india_landed_prices.csv")}
assert float(ind["Q3 2026"]["us_cif_per_mt"]) == 205.4 and float(ind["Q3 2025"]["us_cif_per_mt"]) == 169.7
assert float(ind["Q3 2026"]["au_cif_per_mt"]) == 233.6 and float(ind["Q3 2026"]["ru_cif_per_mt"]) == 162.9
assert round(100 * (205.4 / 169.7 - 1)) == 21 and float(ind["Q3 2025"]["us_over_au_pct"]) == 96.1 and float(ind["Q3 2026"]["us_over_au_pct"]) == 87.9
assert round(float(ind["Q3 2026"]["us_cif_per_st"]) - 108.02) == 78
print("tieout ok: India cross-check matches")

# MSHA, backtest, reserves, Mobile (run msha_check.py, backtest_2025.py, reserve_history.py, mobile_vs_warrior.py)
ms = json.load(open(os.path.join(RESULTS, "msha_summary.json")))
assert ms["total_2025"] == 10203093 and ms["m7_drop_q3_2026"] == 309036
assert [round(ms["rates"][k]["last_four_quarters"], 2) for k in ("Mine 7", "Mine 4", "Blue Creek")] == [4.99, 3.32, 4.98]
pr = {(r["mine"], r["year"]): float(r["st_per_underground_hour"]) for r in res("msha_productivity.csv")}
assert pr[("Blue Creek", "2026")] == 8.28 and pr[("Mine 7", "2026")] == 3.96 and pr[("Mine 4", "2026")] == 4.3
bt = json.load(open(os.path.join(RESULTS, "backtest_summary.json")))
assert round(bt["2025"][0], 2) == 100.04 and round(bt["2025"][1], 1) == 260.5
assert round(bt["9m2026"][0], 2) == 97.92 and round(bt["bear"][0], 2) == 123.04 and round(bt["bear"][1]) == 287
rs = json.load(open(os.path.join(RESULTS, "reserve_summary.json")))
assert round(100 * rs["repl_22_24"]) == 61 and round(100 * rs["repl_22_25"]) == 100 and round(rs["m7_added_2025"], 2) == -0.11
wm = {r["quarter"]: float(r["warrior_pct"]) for r in res("warrior_share_of_mobile.csv")}
assert wm["2026 Q2"] == 87.4 and wm["2025 Q3"] == 75.2
print("tieout ok: MSHA ties to reported 2025 production, backtest, reserve replacement and Mobile share match")

# mine by mine, Blue Creek and the model (run mine_by_mine.py, blue_creek_returns.py, model_and_scenarios.py first)
mb = json.load(open(os.path.join(RESULTS, "mine_by_mine_summary.json")))
assert round(mb["leg_fixed"], 2) == 90.37 and round(mb["bc_fixed"], 2) == 72.37 and mb["mine7_last_year"] == 2035
assert round(100 * mb["real_capm"], 2) == 6.06 and round(mb["nominal_mistake"], 2) == 54.26
assert round(mb["stays"], 2) == 49.15 and round(mb["recovers"], 2) == 75.07 and round(mb["blended"], 2) == 62.11
assert round(mb["reserves_only"], 2) == 57.53 and round(mb["target"], 2) == 66.95
assert round(mb["gap_narrow"], 2) == 73.32 and round(mb["gap_wide"], 2) == 50.98
assert round(mb["mine7_plus20"], 2) == 75.27 and round(mb["mine7_plus40"], 2) == 86.22
assert mb["votes"] == ["HOLD", "SELL", "HOLD"] and round(100 * mb["implied_rate"], 2) == 4.85
assert round(100 * mb["rel_priced"], 1) == 79.2 and round(mb["plv_priced"]) == 250
assert round(mb["per_point"], 2) == 2.97 and round(mb["per_plv10"], 2) == 13.14
g = {r["rate_basis"]: r for r in res("mine_by_mine_rating.csv")}
assert float(g["CAPM"]["value_plus_5"]) == 47.19 and float(g["CAPM"]["value_minus_5"]) == 90.84
mine = {r["year"]: r for r in res("mine_by_mine_69.csv")}
assert float(mine["2027"]["low_vol_share_pct"]) == 37.5 and float(mine["2036"]["low_vol_share_pct"]) == 0.0
assert float(mine["2027"]["net_per_st"]) == 147.18 and float(mine["2034"]["net_per_st"]) == 141.33 and float(mine["2036"]["net_per_st"]) == 103.63
assert float(mine["2036"]["total_mst"]) == 4.98 and float(mine["2036"]["ebitda_musd"]) == 61.7 and float(mine["2036"]["fcf_musd"]) == 20.5
b = json.load(open(os.path.join(RESULTS, "blue_creek_summary.json")))
assert round(b["legacy"], 2) == 112.98 and round(b["bc_cost"]["0.375"], 2) == 91.65 and round(b["bc_cost"]["0.45"], 2) == 95.2
assert round(b["life"], 1) == 19.7 and b["capital"] == 1022.9
bcr = res("blue_creek_returns.csv")
assert [r["irr_pct"] for r in bcr] == [""] * 8 + ["13.0", "15.7", "11.3", "14.0", "7.5", "10.5", "5.4", "8.6"] + [""] * 4
assert [float(r["fcf_musd"]) for r in bcr[-4:]] == [-113.8, -86.3, -131.6, -104.1]
assert [float(r["fcf_musd"]) for r in bcr[:4]] == [12.5, 36.2, -4.9, 21.0]
m7 = json.load(open(os.path.join(RESULTS, "mine7_summary.json")))
assert [r[3] for r in m7["rows"]] == [88, -2, 65] and round(m7["added_ahead"]) == 23
tr = json.load(open(os.path.join(RESULTS, "tree_summary.json")))
assert round(tr["ev"], 2) == 41.55 and round(tr["below"], 3) == 0.975 and tr["votes"] == ["SELL", "SELL", "HOLD"]
assert round(100 * tr["implied"], 2) == 0.48 and round(tr["target"], 2) == 44.68 and round(100 * tr["exp_ret"], 1) == -43.4
assert [round(tr["parts"][k]) for k in ("Mine 7", "Mine 4", "Blue Creek")] == [2288, -400, 280] and round(tr["ncx"]) == 28
assert [round(tr["parts_atl"][k]) for k in ("Mine 7", "Mine 4", "Blue Creek")] == [2288, -40, -73]
assert round(tr["ev_mkt"]) == 4178 and round(tr["plv_need"]) == 239 and round(tr["plv_need0"]) == 250
assert round(tr["lt_need"]) == 252 and tr["above"] == 0
assert [round(tr[k], 2) for k in ("p10", "p50", "p90")] == [17.14, 38.5, 69.41]
assert round(tr["per10"], 2) == 15.08 and round(tr["per_pt"], 2) == 3.48
assert round(tr["gaps"]["narrow"], 2) == 52.25 and round(tr["gaps"]["wide"], 2) == 31.61
assert [round(v, 2) for v in tr["checks"].values()] == [4.11, 23.59, 110.03, 140.38]
g = {r["rate_basis"]: r for r in res("tree_rating.csv")}
assert float(g["CAPM"]["value_plus_5"]) == 31.32 and float(g["CAPM"]["value_minus_5"]) == 60.51
rb = json.load(open(os.path.join(RESULTS, "robustness.json")))
assert [[c[1], c[2], c[5]] for c in rb["cases"]] == [[41.55, 44.68, "SELL"], [112.45, 121.46, "HOLD"], [53.04, 57.12, "SELL"],
                                                     [106.86, 115.41, "HOLD"], [44.37, 47.73, "SELL"], [54.43, 58.62, "HOLD"], [124.1, 134.08, "HOLD"]]
assert [round(x, 2) for x in rb["flex_dist"]] == [29.21, 35.59, 50.69, 70.78, 88.81]
assert round(rb["plv_2026"]) == 243 and round(rb["lv_2026"]) == 199 and round(rb["grade"], 3) == 0.818 and rb["above_graded"] == 4
ps = {(r["ticker"], r["cost_var"]): r for r in res("peer_same_deck.csv")}
assert ps[("HCC", "0.1")]["ev_to_nav_brokers"] == "4.31" and ps[("HCC", "0.1")]["ev_to_nav_spot"] == "1.04"
assert ps[("AMR", "0.1")]["nav_brokers"] == "0" and ps[("AMR", "0.1")]["ev_to_nav_spot"] == "3.34"
pn = {r["ticker"]: r for r in res("peer_nav.csv")}
assert pn["HCC"]["ev_to_npv"] == "0.54" and pn["AMR"]["ev_to_npv"] == "1.03"
gn = {r["plv_usd_per_mt_today"]: r for r in res("grid_nominal.csv")}
assert float(gn["240"]["rel_69"]) == 81.35 and float(gn["200"]["rel_69"]) == 19.63 and float(gn["260"]["rel_69"]) == 112.33
mm = json.load(open(os.path.join(RESULTS, "model_summary.json")))
assert round(mm["q4_net"], 2) == 154.18 and round(mm["q4_old_net"], 2) == 149.69 and mm["q4_tons"] == 3354
assert round(mm["q4_ebitda"]) == 163 and round(mm["q4_eps"], 2) == 1.51 and round(mm["q4_rev"]) == 517
assert round(mm["da_q"], 1) == 68.1 and round(mm["fy_da"], 1) == 246.8 and round(mm["int_q"], 2) == -1.96
assert [round(x) for x in mm["q4_ebitda_band"]] == [140, 186] and round(mm["hva_needed"], 1) == 164.0
assert round(mm["eb27"]) == 501 and round(mm["rev27"]) == 1901 and round(mm["eps27"], 2) == 3.6 and round(mm["eb27_w"]) == 287
assert round(mm["eb27_spot"]) == 816 and round(mm["rev27_spot"]) == 2250
assert {k: round(v, 2) for k, v in mm["mult"].items()} == {"HCC": 5.58, "AMR": 4.69, "CNR": 4.37, "BTU": 2.88, "METC": 6.16}
assert round(mm["peer_mult"], 2) == 4.53 and round(mm["peer_value"], 2) == 65.97 and round(mm["nc_now"], 2) == 92.78
fc = json.load(open(os.path.join(RESULTS, "forward_check.json")))
assert round(fc["f27"], 2) == 245.06 and round(fc["f28"], 2) == 242.37 and round(fc["need_fwd"], 1) == 239.4 and round(fc["need_kpmg"], 1) == 252.3
assert round(fc["v_fwd_flat"], 2) == 83.99 and round(fc["v_fwd_brokers"], 2) == 45.88 and round(fc["v_kpmg"], 2) == 41.55 and round(fc["fwd_real"]) == 232
psf = json.load(open(os.path.join(RESULTS, "peer_surface.json")))["surf"]
assert {t: [round(x) for x in psf[t]["rels"]] for t in psf} == {"HCC": [323, 288, 255, 225], "AMR": [337, 302, 269, 238],
       "METC": [370, 328, 289, 254], "CNR": [327, 279, 239, 205], "BTU": [345, 345, 345, 345]}
assert [round(psf[t]["fwd"]) for t in ("HCC", "AMR", "METC", "CNR", "BTU")] == [266, 281, 303, 263, 312]
pse = json.load(open(os.path.join(RESULTS, "peer_surface.json")))
assert round(pse["elasticity"]["HCC"], 1) == 2.6 and round(pse["elasticity"]["AMR"], 1) == 9.3 and [round(v) for v in pse["metc_capex"].values()] == [306, 357]
assert [round(x) for x in psf["CNR"]["mult"]] == [262, 297] and [round(x) for x in psf["BTU"]["mult"]] == [335, 355]
assert round(fc["v_fwd_r"]) == 75 and round(fc["v_kpmg_r"]) == 38 and [round(v, 1) for v in fc["shift"].values()] == [-17.8, -25.5, -23.6]
bt = json.load(open(os.path.join(RESULTS, "broker_track_record.json")))
assert round(bt["lt21"]) == 155 and bt["beat"] and bt["below"] == [2020]
assert [round(v) for v in bt["real"].values()] == [236, 202, 134, 250, 252, 191, 243]
sp = json.load(open(os.path.join(RESULTS, "met_supply_tracker.json")))
assert sp["group_change_4q"] == 4.9 and sp["warrior_change_4q"] == 4.37
gr = json.load(open(os.path.join(RESULTS, "met_supply_by_grade.json")))
assert round(gr["total"], 2) == 45.92 and round(gr["by"]["low-vol"], 2) == 12.3 and round(gr["top2_low"], 2) == 0.74 and round(gr["mine7_low_share"], 2) == 0.41
cc = json.load(open(os.path.join(RESULTS, "cost_curve.json")))
assert [round(cc[k]["p90"]) for k in ("69_cash", "69_full", "79_cash", "79_full")] == [216, 241, 196, 220] and round(cc["coverage_mt"]) == 150
assert [round(cc[k]) for k in ("anchor_69", "anchor_79", "alpha_plus10", "no_alpha", "no_glencore")] == [229, 208, 237, 199, 223]
assert [round(v) for v in cc["mongolia_bracket"].values()] == [203, 233]
ar = json.load(open(os.path.join(RESULTS, "anchor_range.json")))
assert [round(ar[k][s]) for k in ("69", "79") for s in ("base", "stress_min", "stress_max")] == [229, 186, 256, 208, 182, 256]
ih = json.load(open(os.path.join(RESULTS, "implied_history.json")))["dated"]
v = list(ih.values())
assert len(v) == 24 and round(min(v[:16])) == 209 and round(max(v[:16])) == 226 and round(min(v[16:])) == 217 and round(max(v[16:])) == 245 and round(v[-1]) == 238
ra = json.load(open(os.path.join(RESULTS, "rating_anchor.json")))
assert round(ra["value"], 2) == 58.27 and [round(x, 2) for x in ra["by_esc"].values()] == [55.2, 61.33] and [round(ra["range"][k], 2) for k in ("low", "high")] == [23.24, 104.73]
assert round(ra["target28"], 2) == 55.74 and round(ra["fcf27_after_div"]) == 354 and round(100 * ra["p_above"], 1) == 6.8 and round(ra["wmean"], 2) == 53.67
assert round(ra["target"], 2) == 59.87 and round(ra["t_mult"], 2) == 56.96 and round(ra["t_dcf"], 2) == 62.78 and round(100 * ra["exp_ret"], 1) == -24.3 and ra["rule"] == "SELL" and round(ra["m_own"], 2) == 5.58 and round(ra["m_med"], 2) == 4.53
assert [round(x, 2) for x in ra["alt"].values()] == [46.52, 57.39, 70.37, 65.97] and [round(ra[k], 2) for k in ("hold_below", "buy_below")] == [58.27, 53.13]
assert [round(v) for v in ra["need"].values()] == [255, 224] and ra["old_votes"] == ["HOLD", "SELL", "HOLD"]
assert [round(x, 2) for x in ra["sens"].values()] == [60.66, 55.87, 56.87, 39.71, 51.83] and [round(x, 2) for x in ra["prem"].values()] == [15.54, 36.56]
assert [round(ra["grid"][k], 2) for k in ("69_200", "69_240", "69_260", "79_220", "90_260")] == [25.64, 64.35, 84.77, 74.64, 154.56]
assert [round(x, 2) for x in ra["m7"].values()] == [46.55, 58.9, 68.71] and [round(x, 2) for x in ra["rel"].values()] == [55.77, 60.76]
es = json.load(open(os.path.join(RESULTS, "estimates.json")))
assert [(r[3], r[4], r[5], r[6], r[7]) for r in es["rows"]] == [(2067, 650, 6.02, 481, 11.4), (1901, 501, 3.59, 352, 8.4), (1925, 523, 3.95, 371, 8.8), (2034, 595, 5.12, 433, 10.3), (1816, 400, 1.94, 265, 6.3), (1870, 448, 2.72, 306, 7.3)]
xc = json.load(open(os.path.join(RESULTS, "cross_checks.json")))
assert round(xc["base"] - xc["no45"], 2) == 1.87 and [round(v) for v in xc["moves"].values()] == [92, 78, 27, 121]
assert [round(v, 2) for v in xc["grade"].values()] == [51.09, 39.46] and round(xc["nodrift"], 2) == 60.66 and round(xc["plv_need"]) == 257 and round(xc["rel_need"], 2) == 0.75
assert all(round(b - a) == 1 for a, b in xc["pre45"].values())
tk = {r["date"]: r for r in csv.DictReader(open(os.path.join(RESULTS, "implied_tracker.csv")))}
assert (tk["2024-03-31"]["hcc_simple_plv"], tk["2024-03-31"]["amr_simple_plv"], tk["2026-12-10"]["hcc_simple_plv"], tk["2026-12-10"]["amr_simple_plv"]) == ("236", "313", "258", "274")
lv = {r["quarter"]: r for r in csv.DictReader(open(os.path.join(RESULTS, "lowvol_ledger.csv")))}
assert lv["2026Q3"]["low-vol_mst"] == "2.77" and lv["2022Q1"]["low-vol_mst"] == "3.13"
bt = json.load(open(os.path.join(RESULTS, "backtest_anchor.json")))
assert bt["n"] == 17 and bt["above"]["n"] == 1 and round(100 * bt["above"]["ret"]) == -8 and round(bt["now_gap"]) == 9
qm = json.load(open(os.path.join(RESULTS, "quarterly_model.json")))
assert [r[3] for r in qm["rows"]] == [171, 165, 159, 155] and round(qm["total"][1]) == 650
mn = {r[0]: r for r in json.load(open(os.path.join(RESULTS, "multiples_nav.json")))}
assert [mn[t][3] for t in ("HCC", "AMR", "CNR", "BTU", "METC")] == [5.6, 4.7, 4.4, 2.9, 6.2] and [mn[t][7] for t in ("CNR", "HCC", "AMR", "METC", "BTU")] == [278, 287, 301, 327, 344]
lj = json.load(open(os.path.join(RESULTS, "lowvol_ledger.json")))
assert [round(lj[k], 2) for k in ("worst_first", "worst_last", "worst_min", "worst_max")] == [4.92, 4.79, 4.21, 5.66]
br = [r[1] for r in json.load(open(os.path.join(RESULTS, "bridge.json")))]
assert br == [78.6, 64.72, 57.53, 55.2, 58.27]
dc = json.load(open(os.path.join(RESULTS, "deal_comps.json")))
assert dc["rows"][0][3:7] == [10.9, 14.0, 185, 237] and round(dc["hcc_per_reserve"], 1) == 25.0 and round(dc["hcc_per_annual"]) == 347 and [round(x, 2) for x in dc["hcc_at_whitehaven"]] == [43.93, 55.79]
mb = json.load(open(os.path.join(RESULTS, "multiples_nav_bias.json")))
assert round(mb["mbm_need"]) == 252 and round(mb["bias"]) == 35 and [round(mb["adj"][t]["adjusted_need"]) for t in ("CNR", "HCC", "AMR", "METC", "BTU")] == [243, 252, 266, 292, 309]
vb = json.load(open(os.path.join(RESULTS, "vm_blend.json")))
assert round(100 * vb["share_nc"]) == 27 and round(100 * vb["min_low"]) == 32 and vb["cases"]["other areas like North Central"]["case_a_first_year_over_23"] == 2030 and round(vb["cases"]["other areas like North Central"]["case_b_lom_vm"], 2) == 22.82
dm = json.load(open(os.path.join(RESULTS, "drift_monitor.json")))
mr = json.load(open(os.path.join(RESULTS, "mine7_reconcile.json")))
assert [round(100 * mr["res"][q]["m7_pct"], 1) for q in ("Q3 2025", "Q3 2026")] == [95.7, 94.8] and round(mr["fv_resplit"], 2) == 59.94
wb = json.load(open(os.path.join(RESULTS, "what_to_believe.json")))
assert [round(x) for x in wb["lt_needed"]] == [248, 227] and round(100 * wb["rel"]) == 76 and round(100 * wb["m7"]) == 115 and round(100 * wb["rate"], 2) == 4.67 and round(wb["futures_forever"], 2) == 88.24
assert round(dm["yearly_tph"]["2022"], 2) == 4.44 and round(dm["yearly_tph"]["2024"], 2) == 3.73 and round(dm["tph_last4"], 2) == 3.93
bo = json.load(open(os.path.join(RESULTS, "blue_creek_option.json")))["res"]
assert [round(bo["0.69"][k]) for k in ("npv_at_anchor", "be_full_capex", "be_half_capex")] == [46, 258, 238] and [round(bo["0.79"][k]) for k in ("be_full_capex", "be_half_capex")] == [223, 205]
sm = json.load(open(os.path.join(RESULTS, "short_mechanics.json")))
assert round(sm["dtc"], 1) == 10.0 and sm["borrow_fee_pct"] == 0.26
am = json.load(open(os.path.join(RESULTS, "alpha_mine_by_mine.json")))
assert round(am["need"]) == 283 and round(am["need_idle"]) == 271 and round(am["ev"]) == 1317
print("tieout ok: Mine 7 history, scenario tree, sum of the parts, grid, Q4 and 2027 numbers, futures check, peer ranking, broker record, supply by grade, cost curve, implied history, rating, grid, estimates and the cross-checks match")
