# Is the stock just pricing the futures curve? SGX premium coking coal futures run out to early 2028 with real
# settlements. I put them in place of the brokers' near-term path and ask two things. What long-term price does
# the share price need after the futures run out? And what is Warrior worth if the futures are right and coal then
# settles where each broker says (or where the last future is, held flat in real terms)?
import os
import json
import scenario_tree as ST
import mine_by_mine as MB
from common import RESULTS

CAPM, PRICE, INFL = ST.CAPM, ST.PRICE, ST.INFL


def weighted(deck_names, rate=CAPM):
    w = 1 / len(deck_names)
    return sum(w * pr * pm * ST.value(rate, path, dn, ext) for dn in deck_names
               for _, (pr, path) in ST.RELS.items() for _, (pm, ext) in ST.M7.items())


def solve(f, lo, hi):
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) < PRICE else (lo, mid)
    return (lo + hi) / 2


if __name__ == "__main__":
    f27, f28 = ST.FWD[2027], ST.FWD[2028]
    print(f"SGX futures: 2027 average ${f27:.2f}/mt (12 contracts), early 2028 ${f28:.2f}/mt (3 contracts)")
    from common import rows as _rows
    sep = {r["month"]: float(r["price_usd_mt"]) for r in _rows("forward_curve_sep2026.csv")}
    fc = {r["contract"]: float(r["price_usd_mt"]) for r in _rows("forward_curve.csv")}
    liq = {r["item"]: float(r["value"]) for r in _rows("futures_liquidity.csv")}
    shift = {"Dec 2026": fc["ACFZ2026"] - sep["2026-12"], "Sep 2027": fc["ACFU2027"] - sep["2027-09"], "early 2028": f28 - sep["2028"]}
    print("Curve move since 4 Sep 2026: " + ", ".join(f"{k} {v:+.1f}" for k, v in shift.items()))
    print(f"Open interest {liq['open_interest_contracts']:.0f} contracts x {liq['contract_size_mt']:.0f} t = {liq['open_interest_contracts']*liq['contract_size_mt']/1000:.0f} kt; volume {liq['volume_contracts']:.0f} contracts")
    need_k = solve(lambda L: ST.value(CAPM, MB.stays, f"kpmg:{L}", 20.0), 100, 500)
    need_f = solve(lambda L: ST.value(CAPM, MB.stays, f"fwd:{L}", 20.0), 100, 500)
    print(f"Long-term price needed from 2031 after the brokers' path: ${need_k:.1f}/mt; from 2029 after the futures: ${need_f:.1f}/mt")
    fwd_real = f28 / (1 + INFL) ** 2
    v_fwd_flat = weighted([f"fwd:{fwd_real}"])
    v_fwd_brokers = weighted([f"fwd:{v}" for v in ST.BROKERS.values()])
    v_kpmg = weighted([f"kpmg:{v}" for v in ST.BROKERS.values()])
    print(f"Futures then the last future held flat (${fwd_real:.0f} in 2026 dollars): ${v_fwd_flat:.2f} a share")
    print(f"Futures then each broker's long-term price: ${v_fwd_brokers:.2f}; brokers all the way (the base case): ${v_kpmg:.2f}")
    import peer_surface as PS
    r = PS.wacc("HCC")
    v_fwd_r = weighted([f"fwd:{fwd_real}"], r)
    v_kpmg_r = weighted([f"kpmg:{v}" for v in ST.BROKERS.values()], r)
    print(f"At the {r*100:.2f}% peer-method rate: futures then flat ${v_fwd_r:.2f}, brokers ${v_kpmg_r:.2f}")
    print(f"Price ${PRICE}")
    json.dump({"f27": f27, "f28": f28, "need_kpmg": need_k, "need_fwd": need_f, "fwd_real": fwd_real,
               "v_fwd_flat": v_fwd_flat, "v_fwd_brokers": v_fwd_brokers, "v_kpmg": v_kpmg, "v_fwd_r": v_fwd_r, "v_kpmg_r": v_kpmg_r, "shift": shift},
              open(os.path.join(RESULTS, "forward_check.json"), "w"), indent=1)
