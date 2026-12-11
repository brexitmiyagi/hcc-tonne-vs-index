# The US met coal group side by side: EV / consensus 2027 EBITDA (Seeking Alpha, seen 11 Dec 2026); met NAV with
# every company on the same public deck and the same long-term price (the central 69% anchor), using the simple
# one-company method in peer_surface.py at the 8.30% rate; and the long-term price each stock's EV needs on that
# deck (the cleaner comparison, since several NAVs are negative at the anchor). Peabody and Core are met-only after valuing thermal at
# 4x EBITDA. Ramaco's NAV ignores its rare-earth project.
import json
import os
import peer_surface as PS
import scenario_tree as ST
from common import rows, save, RESULTS

cons = {(r["ticker"], r["item"], r["period"]): float(r["value"]) for r in rows("consensus_and_peers.csv")}
ar = json.load(open(os.path.join(RESULTS, "anchor_range.json")))
L = ar["69"]["base"]


def plv_pub(y, L_, path):
    return ST.deck(f"pub:{L_}", y)


PS.plv = plv_pub
out = []
for t in ("HCC", "AMR", "CNR", "BTU", "METC"):
    tev, e27 = cons[(t, "tev_musd", "latest")], cons[(t, "ebitda_musd", "FY2027")]
    nav = PS.nav(t, L, 0.69, "pub")
    met_ev = PS.met_ev(t)
    need = PS.implied(t, 0.69, "pub")
    out.append([t, round(tev), round(e27), round(tev / e27, 1), round(nav), round(met_ev), round(met_ev / nav, 2) if nav > 0 else "", round(need)])
    print(f"{t}: EV ${tev:,.0f}m / consensus 2027 EBITDA ${e27:,.0f}m = {tev/e27:.1f}x; met NAV at ${L:.0f} long term ${nav:,.0f}m"
          f" vs met EV ${met_ev:,.0f}m" + (f" = {met_ev/nav:.2f}x" if nav > 0 else " (NAV negative)") + f"; EV needs ${need:.0f}/mt long term")
save("multiples_nav.csv", ["ticker", "tev_musd", "ebitda27_consensus", "ev_ebitda27", "met_nav_musd", "met_ev_musd", "ev_nav", "needs_lt_plv"], out)
json.dump(out, open(os.path.join(RESULTS, "multiples_nav.json"), "w"), indent=1)

# Method bias. The simple method holds each company's mix and costs flat for its whole reserve life. For Warrior I
# can compare it with the mine-by-mine model on the same settings (public deck, High Vol A flat at 69%, no grade
# drift, no real escalation). The gap is the simple method's bias for Warrior; I subtract the same dollar gap from
# every peer as a rough correction, and compare with each producer's own breakevens on the cost curve.
import rating_anchor as RA  # noqa: E402
import csv  # noqa: E402
lo, hi = 150.0, 450.0
for _ in range(60):
    m = (lo + hi) / 2
    v = RA.ev(ST.CAPM, {"x": (1.0, (lambda y: 0.69), 0.0)}, override=m, grade=RA.NO_DRIFT, esc={0.0: 1.0})
    lo, hi = (m, hi) if v < ST.PRICE else (lo, m)
mbm = (lo + hi) / 2
simple = {r[0]: r[7] for r in out}
bias = simple["HCC"] - mbm
be = {}
for r in csv.DictReader(open(os.path.join(RESULTS, "cost_curve.csv"))):
    if r["case"] in ("69_cash", "69_full"):
        be.setdefault(r["producer"], {})[r["case"]] = float(r["breakeven_plv"])
names = {"HCC": "Warrior Met Coal", "AMR": "Alpha Metallurgical", "CNR": "Core Natural Resources met", "BTU": "Peabody seaborne met", "METC": "Ramaco"}
adj = {}
print(f"Warrior needs ${mbm:.0f} on the mine-by-mine model and ${simple['HCC']} on the simple method, a ${bias:.0f} bias")
for t in ("HCC", "AMR", "CNR", "BTU", "METC"):
    a = simple[t] - bias
    b = be[names[t]]
    adj[t] = {"adjusted_need": a, "cash_be": b["69_cash"], "full_be": b["69_full"]}
    print(f"  {t}: needs ${a:.0f} after the correction; its own breakeven on the curve ${b['69_cash']:.0f} cash, ${b['69_full']:.0f} full-cycle;"
          f" premium over full-cycle ${a - b['69_full']:+.0f}")
d = json.load(open(os.path.join(RESULTS, "multiples_nav.json")))
json.dump({"rows": d, "mbm_need": mbm, "bias": bias, "adj": adj}, open(os.path.join(RESULTS, "multiples_nav_bias.json"), "w"), indent=1)
