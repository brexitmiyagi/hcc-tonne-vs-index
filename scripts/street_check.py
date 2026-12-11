# What the Street's 2027 EPS ($7.76) needs, in my model's terms.
# EPS here = (EBITDA - depreciation - net interest) x (1 - tax) / diluted shares.
import valuation as v
from common import ST_PER_MT

NET_INTEREST = 15.0   # $m: 2026 guidance interest expense $20-25m less interest income $3-8m
street = v.m["street_eps_2027"]
shares = v.m["diluted_shares_q3_2026_thousands"] / 1000


def eps(rel, plv_mt):
    plv = plv_mt * ST_PER_MT
    net = v.CAPTURE * ((1 - v.HVA_SHARE) * plv + v.HVA_SHARE * rel * plv)
    cost = v.COST_FIXED + v.COST_VAR * net
    ebitda = v.TONS_M_ST * (net - cost) - v.SGA
    return (ebitda - v.DA_TAX - NET_INTEREST) * (1 - v.TAX) / shares


def solve(f, lo, hi):
    for _ in range(100):
        mid = (lo + hi) / 2
        if f(mid) < street:
            lo = mid
        else:
            hi = mid
    return mid


deck = v.m["plv_2026_27_usd_per_mt"]
print()
print(f"My 2027 EPS at the government PLV deck (${deck}/t) and today's 69% relativity: ${eps(0.69, deck):.2f}")
r = solve(lambda x: eps(x, deck), 0.3, 1.5)
print(f"Relativity needed for the Street's ${street}: {100*r:.1f}%")
p = solve(lambda x: eps(0.69, x), 100, 600)
print(f"PLV needed at 69% relativity: ${p:.0f}/mt (${p*ST_PER_MT:.0f}/st)")
