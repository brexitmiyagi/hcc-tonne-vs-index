# What you have to believe to pay $79.54, next to my central case and the futures strip. Each row moves one input
# with everything else at my central case (public deck to 2030, High Vol A 50/50 at 69% or recovering to 79%,
# 0%/1% real escalation, grade drift 25%, Mine 7 reserve additions 25/50/25), and solves for the level that gives
# $79.54. "Futures strip forever": SGX futures to early 2028, then the early-2028 level flat in real terms.
import json
import os
import io
import contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import rating_anchor as RA
    import scenario_tree as ST
    import mine_by_mine as MB
from common import save, RESULTS

P = ST.PRICE


def solve(fn, lo, hi):
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if fn(m) < P else (lo, m)
    return (lo + hi) / 2


central = RA.ev(RA.CAPM)
# long-term price, both High Vol A paths shifted together
lt_shift = solve(lambda d: RA.ev(RA.CAPM, shift=d), -50, 150)
# High Vol A relativity held flat (both paths) at the central anchors
rel = solve(lambda r: RA.ev(RA.CAPM, {"x": (1.0, (lambda y, rr=r: rr), RA.A69)}), 0.5, 1.2)
# Mine 7 realization, flat for life, at the central anchors, no drift
m7 = solve(lambda f: RA.ev(RA.CAPM, grade={"x": (1.0, (lambda y, ff=f: ff))}), 0.8, 2.0)
# discount rate
rate = None
lo, hi = 0.0, 0.2
for _ in range(60):
    m = (lo + hi) / 2
    lo, hi = (m, hi) if RA.ev(m) > P else (lo, m)
rate = (lo + hi) / 2
fut_L = ST.FWD[2028]
fut = RA.ev(RA.CAPM, {"stays": (0.5, MB.stays, fut_L), "recovers": (0.5, MB.recovers, fut_L)}, deck="fwd")
rows = [["Long-term premium low-vol (69% / 79% paths)", f"${RA.A69:.0f} / ${RA.A79:.0f}", f"${RA.A69+lt_shift:.0f} / ${RA.A79+lt_shift:.0f}"],
        ["High Vol A relativity, flat", "69% then 50/50 recovery to 79%", f"{rel:.0%}"],
        ["Mine 7 realization, flat for life", "100% (25% chance of a slide to 86%)", f"{m7:.0%}"],
        ["Discount rate", f"{100*RA.CAPM:.2f}%", f"{100*rate:.2f}%"]]
print(f"Central case ${central:.2f}. To get ${P}:")
for r in rows:
    print(f"  {r[0]}: mine {r[1]}, needed {r[2]}")
print(f"Futures strip forever (futures to early 2028, then ${fut_L:.2f} flat in real terms, both High Vol A paths): ${fut:.2f}")
save("what_to_believe.csv", ["input", "central_case", "needed_for_price"], rows)
json.dump({"central": central, "lt_shift": lt_shift, "lt_needed": [RA.A69 + lt_shift, RA.A79 + lt_shift], "rel": rel, "m7": m7, "rate": rate,
           "futures_forever": fut, "fut_L": fut_L}, open(os.path.join(RESULTS, "what_to_believe.json"), "w"), indent=1)
