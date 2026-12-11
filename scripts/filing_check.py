# The Q3 2026 10-Q says premium LV FOB prices "averaged approximately $278.57 per metric ton
# during the third quarter". The Q3 call says the PLV FOB Australia averaged $225 per short ton for the
# quarter and $252 in September. Converting both to the same unit shows which one the 10-Q matches.
from common import ST_PER_MT

tenq_q3_mt = 278.57
call_q3_st, call_sep_st = 225.0, 252.0
tenq_q2_mt, call_q2_st = 238.27, 216.0

print(f"10-Q Q3 figure in short tons: ${tenq_q3_mt*ST_PER_MT:.2f}")
print(f"Call Q3 average ${call_q3_st:.0f}/st = ${call_q3_st/ST_PER_MT:.2f}/mt; call September ${call_sep_st:.0f}/st = ${call_sep_st/ST_PER_MT:.2f}/mt")
print(f"Q2 check: 10-Q ${tenq_q2_mt}/mt = ${tenq_q2_mt*ST_PER_MT:.2f}/st vs call ${call_q2_st:.0f}/st")
# S&P Global (21 Oct 2026): PLV FOB Australia ended Q3 at $272.10/mt, up $28.60 from the start of the quarter,
# and peaked at $284.90 on 10 Sept. A quarter that started at $243.50 and never went above $284.90
# cannot average $278.57 unless it sat near the peak almost the whole time.
start = 272.10 - 28.60
print(f"S&P: Q3 started at ${start:.2f}/mt, ended at $272.10, peak $284.90")
assert abs(tenq_q2_mt * ST_PER_MT - call_q2_st) < 1.5, "Q2 figures should agree"
assert abs(tenq_q3_mt * ST_PER_MT - call_sep_st) < 1.5, "10-Q Q3 figure should match the September average"
print("The 10-Q's Q3 'average' matches the call's September average, not the quarter.")
