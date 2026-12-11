# How fair value moved between drafts of this piece, one change at a time, on today's code. Each step adds one
# change to the one before. Values are today's fair value per share at the 8.30% rate; Mine 7 reserve additions
# 25/50/25 and High Vol A 50/50 throughout. The first step is the earlier draft's set-up (futures to 2028, the
# 90th-percentile anchor before Glencore was added, Mine 7 at full premium, no real cost escalation).
import json
import os
import mine_by_mine as MB
import rating_anchor as RA
from common import save, RESULTS

ar = json.load(open(os.path.join(RESULTS, "anchor_range.json")))
old = (ar["69"]["p90_cases"]["without Glencore"], ar["79"]["p90_cases"]["without Glencore"])
new = (ar["69"]["base"], ar["79"]["base"])


def paths(a):
    return {"stays": (0.5, MB.stays, a[0]), "recovers": (0.5, MB.recovers, a[1])}


steps = [
    ("Earlier set-up: futures, nine-producer 90th percentile, full premium, no escalation",
     RA.ev(RA.CAPM, paths(old), grade=RA.NO_DRIFT, deck="fwd", esc={0.0: 1.0})),
    ("Add Glencore to the curve (anchor $236/$221 to $229/$208)", RA.ev(RA.CAPM, paths(new), grade=RA.NO_DRIFT, deck="fwd", esc={0.0: 1.0})),
    ("Public deck to 2030 instead of futures to 2028", RA.ev(RA.CAPM, paths(new), grade=RA.NO_DRIFT, esc={0.0: 1.0})),
    ("Mine 7 grade drift weighted 25%", RA.ev(RA.CAPM, paths(new), esc={0.0: 1.0})),
    ("Real cost escalation 50/50 at 0% and 1% a year", RA.ev(RA.CAPM, paths(new))),
]
out, prev = [], None
for name, v in steps:
    d = "" if prev is None else f" ({v - prev:+.2f})"
    print(f"{name}: ${v:.2f}{d}")
    out.append([name, round(v, 2), "" if prev is None else round(v - prev, 2)])
    prev = v
save("bridge.csv", ["step", "fair_value", "change"], out)
json.dump(out, open(os.path.join(RESULTS, "bridge.json"), "w"), indent=1)
