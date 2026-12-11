# The weighted tree as a distribution: what share of the weighted cases sits at or below each fair value.
# Reads the leaves rating_anchor.py writes, merges equal values, and prints the share above today's price.
import csv
import os
from common import save, RESULTS

PRICE = 79.54
rows = [(float(r["fair_value"]), float(r["weight"])) for r in csv.DictReader(open(os.path.join(RESULTS, "value_distribution.csv")))]
agg = {}
for v, w in rows:
    agg[v] = agg.get(v, 0.0) + w
run, out, median = 0.0, [], None
for v in sorted(agg):
    run += agg[v]
    if median is None and run >= 0.5:
        median = v
    out.append([v, round(100 * run, 2)])
save("value_distribution_cdf.csv", ["fair_value", "share_of_cases_at_or_below_pct"], out)
above = sum(w for v, w in rows if v > PRICE)
print(f"{len(rows)} weighted cases, {len(out)} distinct values; weighted median ${median:.2f}; above ${PRICE}: {100*above:.1f}%")
