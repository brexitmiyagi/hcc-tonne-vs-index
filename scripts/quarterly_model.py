# 2027 by quarter and by mine. Each quarter prices premium low-vol at the average of that quarter's SGX futures
# contracts (data/forward_curve.csv), with High Vol A at 69%, the Pacific netback gap and the Atlantic share as in
# the main model. Volumes are the model's 2027 tons by mine split evenly across quarters (I have no quarterly mine
# plan), so the quarters differ only by price. D&A, interest and tax as in estimates.py.
import json
import os
import mine_by_mine as MB
import scenario_tree as ST
import estimates as ES
from common import rows, save, RESULTS

fc = [r for r in rows("forward_curve.csv") if r["expiry"].startswith("2027")]
Q = {q: [float(r["price_usd_mt"]) for r in fc if (int(r["expiry"][5:7]) - 1) // 3 + 1 == q] for q in (1, 2, 3, 4)}
sched = dict(MB.schedule(MB.BASE_RES))[2027]
keep = ST.FWD[2027]
out, tot = [], [0.0, 0.0, 0.0]
for q, ps in Q.items():
    ST.FWD[2027] = sum(ps) / len(ps)
    f = ST.flow(2027, sched, 0.69, "fwd:236")
    rev = {k: v[0] / 4 for k, v in f.items()}
    eb = {k: v[1] / 4 for k, v in f.items()}
    e = sum(eb.values())
    ebt = e - ES.DA / 4 + ES.INT / 4
    eps = (ebt - ES.TAX * max(ebt, 0)) / ES.SH
    tot = [tot[0] + sum(rev.values()), tot[1] + e, tot[2] + eps]
    out.append([f"Q{q} 2027", round(ST.FWD[2027], 2), round(sum(rev.values())), round(e)] + [round(eb[k]) for k in ("Mine 7", "Mine 4", "Blue Creek")] + [round(eps, 2)])
    print(f"Q{q} 2027: PLV ${ST.FWD[2027]:.2f}/mt, revenue ${sum(rev.values()):,.0f}m, EBITDA ${e:,.0f}m (Mine 7 ${eb['Mine 7']:,.0f}m,"
          f" Mine 4 ${eb['Mine 4']:,.0f}m, Blue Creek ${eb['Blue Creek']:,.0f}m), EPS ${eps:.2f}")
ST.FWD[2027] = keep
print(f"2027 by quarter: revenue ${tot[0]:,.0f}m, EBITDA ${tot[1]:,.0f}m, EPS ${tot[2]:.2f}; tons {', '.join(f'{k} {v:.2f} Mst' for k, v in sched.items())}")
save("quarterly_model_2027.csv", ["quarter", "plv_usd_mt", "revenue_musd", "ebitda_musd", "ebitda_mine7", "ebitda_mine4", "ebitda_blue_creek", "eps"], out)
json.dump({"rows": out, "total": tot}, open(os.path.join(RESULTS, "quarterly_model.json"), "w"), indent=1)
