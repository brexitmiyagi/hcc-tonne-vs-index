# Short mechanics for a SELL: days to cover and the cost to borrow. Days to cover = shares short / average daily
# volume over the last 20 sessions. Borrow fee and availability are Interactive Brokers' (via IBorrowDesk), one
# broker's view, not the whole market. Dividends: a short pays the regular $0.08 a quarter and any special.
import json
import os
from common import rows, RESULTS

d = {r["item"]: float(r["value"]) for r in rows("short_data.csv")}
dtc = d["shares_short"] / d["avg_daily_volume_20d"]
cost = d["borrow_fee_pct"] / 100 * 79.54 + 4 * 0.08
print(f"Short interest {d['short_interest_pct_float']}% of float, {d['shares_short']:,.0f} shares; days to cover {dtc:.1f}")
print(f"Borrow fee {d['borrow_fee_pct']}% a year at Interactive Brokers, {d['ibkr_shares_available']:,.0f} shares available there")
print(f"Carry for a year short at $79.54: borrow ${d['borrow_fee_pct']/100*79.54:.2f} + regular dividends $0.32 = ${cost:.2f} a share, before any special")
json.dump({"dtc": dtc, "carry": cost, **d}, open(os.path.join(RESULTS, "short_mechanics.json"), "w"), indent=1)
