# hcc-tonne-vs-index

This is the data and code behind my Seeking Alpha piece on Warrior Met Coal (HCC), "Paying Futures Prices For Coal The Forecasters Don't See", December 2026.

The short version. Warrior at $79.54 (10 Dec 2026) is close to what the futures strip held forever pays ($88.24). My central case (public deck to 2030, a $229/$208 cost-curve anchor after, 0%/1% real escalation from 2031, Mine 7 grade drift 25%) gives fair value $58.27. To pay $79.54 you need long-term coal of $248/$227, or High Vol A at 76% for good, or a 4.67% discount rate (Mine 7 at 115% of the index would also do it, which can't happen). Mine 7 realizes about 95% of the index once freight on Asian High Vol A is taken out (Q3 2025 95.7%, Q3 2026 94.8%). 12-month target $59.87, the average of Warrior's own multiple on my 2027 EBITDA ($56.96) and the DCF rolled forward ($62.78): -24.3%, SELL. Model frozen 11 Dec 2026; see What changed.

Earlier versions of this repo used a single government price deck I could no longer re-open, then a 50/50 split between Westpac and spot that decided the answer by construction, a peer-multiple blend and, briefly, a real-vs-nominal mismatch. Those scripts (valuation.py, scenario_valuation.py, mine_by_mine.py) are kept as cross-checks; the rating now comes from scenario_tree.py.

## How to run it

Python 3, standard library only. From anywhere:

```
python scripts/index_vs_tonne.py
python scripts/price_bridge.py
python scripts/cost_and_subsidy.py
python scripts/filing_check.py
python scripts/valuation.py
python scripts/street_check.py
python scripts/tariff_wall.py
python scripts/discount_anatomy.py
python scripts/scenario_valuation.py
python scripts/india_check.py
python scripts/msha_check.py
python scripts/mine_by_mine.py
python scripts/blue_creek_returns.py
python scripts/backtest_2025.py
python scripts/reserve_history.py
python scripts/mobile_vs_warrior.py
python scripts/mine7_history.py
python scripts/scenario_tree.py
python scripts/peer_nav.py
python scripts/model_and_scenarios.py
python scripts/robustness.py
python scripts/peer_same_deck.py
python scripts/forward_check.py
python scripts/peer_surface.py
python scripts/broker_track_record.py
python scripts/met_supply_tracker.py
python scripts/met_supply_by_grade.py
python scripts/cost_curve.py
python scripts/anchor_range.py
python scripts/implied_history.py
python scripts/estimates.py
python scripts/rating_anchor.py
python scripts/cross_checks.py
python scripts/implied_tracker.py
python scripts/lowvol_ledger.py
python scripts/backtest_anchor.py
python scripts/quarterly_model.py
python scripts/multiples_nav.py
python scripts/bridge.py
python scripts/deal_comps.py
python scripts/vm_blend.py
python scripts/drift_monitor.py
python scripts/blue_creek_option.py
python scripts/short_mechanics.py
python scripts/mine7_reconcile.py
python scripts/what_to_believe.py
python scripts/alpha_mine_by_mine.py
python scripts/cost_curve_chart.py
python scripts/value_distribution.py
python scripts/tieout.py
```

Run them in that order (later scripts read earlier results) and tieout.py last. It checks the numbers in the post against what the other scripts wrote to results/ and fails if anything drifted.

## What each script gives you

- index_vs_tonne.py: the PLV and High Vol A index levels from the calls next to Warrior's net price. PLV +35.5%, High Vol A +9.9%, Warrior +5.7%, 13% pass-through, and High Vol A at $154 in Q2 2025 vs $155 in Q3 2026.
- price_bridge.py: splits the $7.69 change into index moves (+$34.7), the mix shift to 68% High Vol A (-$15.3) and lower capture (-$11.7, about $8 of it the fixed-price inventory sale). Also the roughly $53m the mix cost in Q3.
- cost_and_subsidy.py: the Section 45X credit per ton ($3.09 in Q3, 8% of the $38.58 cash margin) and the margin with and without it.
- filing_check.py: shows the Q3 10-Q's "$278.57 per metric ton" average lines up with the September average from the call, not the quarter.
- valuation.py: my earlier, simpler cash flow model that holds today's mix for 17 years. I keep it as a cross-check; the rating now comes from mine_by_mine.py. It gives the CAPM rate (8.30%), value per share at 69%, 80% and 92% relativity, the three-rate rating grid, the $66.43 target and the 76.6% relativity the price implies.
- street_check.py: what relativity or PLV price the Street's $7.76 2027 EPS needs in my model.
- tariff_wall.py: China's share of US met coal exports by quarter since 2017, the average US export price as a % of PLV (65.1% in Q1 2026, a 78.7% average before the rally), the 2024 price of US coal shipped to China against everywhere else, Mobile district volumes against Warrior's tons, Alpha's indexed vs other export realizations, the odds the share price implies for High Vol A getting back to 79% (76%), the size of the duty on a High Vol A cargo ($43.40 a ton before freight, 62% of the $70 gap), the CFR China premium ($18) and the coking coal line on China's import list, all US coal to China in 2024 and 2025 (met plus steam, down 92.4%, which matches the National Coal Council's 92%), and the ceiling on what the tariff alone could be worth (86% relativity, $100.70).
- discount_anatomy.py: splits the $81.44 Q3 discount to PLV with every ton counted once (Mine 7 at PLV, Atlantic High Vol A at the East Coast index, Pacific High Vol A backed out of the reported net price). Pacific netback $108.02 in Q3 2026 ($90 in Q3 2025), $98-115 across the sensitivity table, $40-57 under the East Coast index. Also Mobile's share of US met exports (record 30.2% in Q2 2026, 83% of H1 2026 growth) and US High Vol A vs Australian low-vol HCC relativity.
- scenario_valuation.py: the same 50/50 case on the simpler model, kept to show what holding the mix forever is worth. 50/50 blend of relativity staying at 69% ($61.64) or recovering to 79% by 2029 ($81.06) = $71.35 at CAPM, target $76.95, votes HOLD/SELL/HOLD.
- india_check.py: India's coking coal imports (ITC-HS 27011910) by origin from the Ministry of Commerce TradeStat database, landed $/mt by quarter. US $169.7 -> $205.4 (+21%) Q3 2025 to Q3 2026; Australia $233.6, Russia $162.9 in Q3 2026; US/Australia 96% -> 88%.
- msha_check.py: each mine's quarterly production and underground hours from MSHA. 2025 adds up to 10,203,093 st against Warrior's reported 10,203k; Mine 7 fell 309,036 st from Q2 to Q3 2026 (the CFO said 309,000); last-four-quarter run rates Mine 7 4.99m, Mine 4 3.32m, Blue Creek 4.98m st; Blue Creek 8.28 st per underground hour in 2026 against 3.96 at Mine 7.
- mine7_history.py: Mine 7's planned end date in each of its technical reports (2034, 2035, 2039) and the coal it added against what it mined: 88% over 2022-2024, none in 2025, 65% over 2022-2025. At that pace it would add about 23 Mt through 2033.
- scenario_tree.py: the rating model. Nominal throughout: the KPMG survey's median nominal path to 2030 ($224.50, $220, $220, $223/mt), then each of ten contributors' long-term real price grown at breakeven inflation; costs escalated at 2.11%; discounted at 8.30%. All mines run as Warrior plans; a year that loses cash counts as zero. Sixty outcomes (10 brokers x 2 relativity paths x Mine 7 adding 0/20/40 Mt at 25/50/25). Weighted value $39.96, 12-month $42.95, expected return -45.3%, 10th/50th/90th percentiles $16.52/$37.38/$68.78, price above 97.5% of outcomes, votes SELL/SELL/HOLD. Long-term price needed $252/mt; 0 of 10 brokers at or above it. Sum of the parts with a range for which mine supplies the Atlantic tons (Mine 7 $2,257m; Blue Creek -$108m to $246m; Mine 4 -$417m to -$58m). Checks on Westpac and spot, the grid, and the Pacific gap sensitivity.
- robustness.py: reruns the tree for each objection: brokers read as a lower grade (prices divided by the 0.818 average low-vol HCC relativity), 25% flexible costs with idling, the Australian government's premium hard coking coal deck (REQ Sept 2026 Table 1.2), and spot. Also the grade check: brokers' 2026 median $241 vs premium low-vol about $243 and second-tier about $199. Prints the flexible-cost distribution ($29.21 to $88.81, 95% below the price).
- peer_same_deck.py: Warrior and Alpha on the same broker distribution and the same simple method. Alpha's mines are worth about nothing on brokers; on spot Warrior is 1.04x and Alpha 3.34x this simple NAV. Harsh on Alpha (its fixed-price domestic contracts are treated as index-linked).
- peer_nav.py: enterprise value against each company's own technical-report NPVs: Warrior 0.54x ($7.7bn at 9%, escalating prices), Alpha 1.03x ($1.37bn at 15.8%, flat port prices). Not like for like, and the note says so.
- mine_by_mine.py: the real-terms version, kept as a cross-check. Each mine runs at its MSHA rate until its 10-K reserves are gone (Blue Creek then mines its 54.0 Mt of resources). Mine 7 runs out in 2035. Mine 7 tons get PLV, Atlantic High Vol A (13% of tons) the East Coast index, Pacific High Vol A the index less the Q3 gap of $46.98. Costs are $90.37 a ton fixed at the legacy mines and $72.37 at Blue Creek plus 10% of price. While Mine 7 runs all mines run; after that a mine that loses cash idles. Less the $64.5m ARO. Flat prices and costs, so cash flows are in today's dollars and discounted at a real rate (8.30% CAPM less 2.11% breakeven inflation = 6.06%). Gives stays-69% $49.15, recovers-to-79% $75.07, 50/50 $62.11, target $66.95, votes HOLD/SELL/HOLD, the 79.1% relativity or $250/mt PLV the price implies, the Mine 7 reserve sensitivity (+20 Mt $75.27, +40 Mt $86.22) and the Pacific gap sensitivity ($73.32 at $10 narrower, $50.98 at $10 wider). It also prints what the same cash flows are worth at the nominal rate ($54.26), the mistake an earlier version of my model made.
- blue_creek_returns.py: bounds Blue Creek's cash cost at $91.65-95.20 a ton from the Q3 call and MSHA mix, and works out what the $1,022.9m earns at the Q3 netback (never paid back, even counting no overhead), the reserve deck ($168-209/mt) and 79% relativity (8.6-10.5% a year incremental, 5.4-7.5% with a share of SG&A).
- backtest_2025.py: gives the engine 2025's actual net price, tons and MSHA mix. Cash cost $100.04 vs actual $101.30; adjusted EBITDA $260.5m vs actual $256.5m. 2025 is out of sample.
- reserve_history.py: Mines 4 and 7 reserves from each 10-K against what MSHA says they mined. 61% replacement over 2022-2024, 100% over 2022-2025 counting the federal leases; Mine 7 alone added nothing in 2025.
- mobile_vs_warrior.py: Warrior's tons sold as a share of EIA's Mobile met coal exports, 75-92% in each of the last six quarters.
- model_and_scenarios.py: Q4 2026 priced bucket by bucket on Westpac's $250/mt Q4 forecast (net price $154.18, revenue $517m, adjusted EBITDA $163m, EPS $1.51 vs consensus $545m / $177m / $1.65; Q4 D&A at Q3's $68.1m puts FY2026 at $246.8m, inside guidance; High Vol A +/-$10 gives $140-186m; the Street needs about $164), a quarterly three-statement roll from the 30 Sep 2026 balance sheet to Q4 2027 (FY2027 on Westpac at 69%: revenue $1,663m, EBITDA $287m; on spot: $2,250m and $816m, close to consensus $2,263m and $750m), peer EV/2027 EBITDA on consensus (HCC 5.58x, AMR 4.69x, CNR 4.37x, BTU 2.88x, METC 6.16x; AMR and CNR average 4.53x gives $65.97), and the tariff cases from the earlier version. Peers are a cross-check only.
- forward_check.py: puts the SGX futures (2027 average $245.06, Jan-Mar 2028 $242.37) in place of the brokers' near-term path. The price needs $239 a ton long term from 2029 after the futures, against $252 from 2031 after the brokers. Value per share: futures then the last future held flat in real terms ($232) $83.99; futures then each broker's long-term price $45.88; brokers throughout $41.55. At the 9.90% rate the peer method gives Warrior, $75.09 and $37.65.
- peer_surface.py: the long-term premium low-vol price each stock implies, as a surface across High Vol A relativity (60/69/79/90%), on the brokers' path and on the futures path. Each company sells a basket of premium low-vol and High Vol A in its own mix, scaled to its Q3 2026 realization; 2027 fixed-price domestic tons held at contract; 10% variable cost. Discount rate per company: Seeking Alpha 24-month betas unlevered, group median asset beta 1.055 relevered at each company's debt, CAPM equity, 8% pre-tax debt (my assumption). Core and Peabody: thermal at 4x run-rate EBITDA (3x and 5x shown) less Peabody's ARO; the rest of EV is met. At 69%: Core $291, Warrior $302, Alpha $310, Ramaco $342, Peabody $357. Also value elasticities (Warrior 2.4% per 1%, Alpha 8.0%), Ramaco's capex sensitivity ($319-372) and Warrior on this method at 8.30% ($288, against $252 in the mine-by-mine model).
- broker_track_record.py: KPMG long-term medians from eight editions back to Dec 2015/Jan 2016, restated in 2026 dollars at 2.11% a year, against the annual prices I could verify (2021, 2024, 2025, 2026).
- met_supply_tracker.py: quarterly MSHA production by producer. Last four quarters vs the four before: group +4.90 Mst, Warrior +4.37 Mst (89%), Core's Leer, Leer South and Beckley +0.78, Alpha -0.09, Ramaco -0.26.
- met_supply_by_grade.py: the same mines graded from company filings (data/msha_met_mines_by_grade.csv has the source for each). Low-vol 12.30 Mst (27%), mid-vol 7.23 (16%), high-vol 18.35 (40%), not classified 8.04 (18%); Mine 7 41% and Buchanan 33% of low-vol.
- cost_curve.py: breakeven premium low-vol for ten producers (about 150 Mt), solved at each price (Queensland royalty tiers on the A$ price, US realizations as a premium low-vol / High Vol A mix, Glencore's steelmaking coal at its guided FOB cash cost and mix discount, 10% of cash cost variable), at 69% and 79% High Vol A, cash and full-cycle. US short tons converted to metric. 90th percentile interpolated between volume midpoints: $216/$241 at 69%, $196/$220 at 79%; anchors $229 and $208. Without Glencore the 69% cash figure is $223. Mongolia bracket (63.59 Mt as the cheapest block): $212 cash / $238 full-cycle. Fragility: Alpha +$10 cost -> $237, Alpha removed -> $199.
- implied_history.py: the long-term price today's model needs to match every quarter-end enterprise value since March 2021 (plus Blue Creek capital still to spend), discounted at that date's ten-year yield plus 3.29 points: $209-226 through 2024, $217-245 since, $238 now.
- anchor_range.py: the central anchor (90th percentile, all ten producers: $229 at 69%, $208 at 79%) and the stress tests around it (80th/85th percentiles; without Glencore; without Alpha; Mongolia's 90 Mt as the cheapest block; 15 Mt of missing high-cost tons at the top). Stress range $186-256 at both relativities.
- rating_anchor.py: fair value $58.27 (0% escalation $55.20, 1% $61.33; escalation applies from 2031 to both the anchor and costs; stress range $23.24-$104.73); weighted tree of 360 cases including anchor percentile (80/85/90th at 20/30/50%) and sample (all ten 60%, four stress samples 10% each): mean $53.67, chance above the price 6.8%, mostly the missing-high-cost-tons sample. 12-month target $59.87 = average of the multiple view $56.96 (5.58x on $523m + $92.8m net cash; on 2028 EBITDA with 2027 cash banked $55.74) and the DCF rolled forward $62.78. SELL at -24.3%; HOLD below $58.27. Alternatives: peer median $46.52, peer on futures $57.39, own on futures $70.37, peer on consensus $65.97. Mine 7 premium over second-tier $15.54, over High Vol A $36.56. No drift $60.66, 50% drift $55.87, futures deck $56.87, brokers $39.71, 9.9% $51.83.
- estimates.py: 2027-2028 revenue, EBITDA, EPS and free cash flow on the futures and the brokers' path, on the same D&A, interest and tax as model_and_scenarios.py (it asserts the 2027 brokers EPS matches: $3.59). FCF yield on the 10 Dec market cap and FCF per share after the regular dividend.
- cross_checks.py: the odd-looking numbers. 45X is in the 2026 cost base; taking it out of 2027-2029 costs $1.81 a share, and pre-July-2025 implied prices move by $1. Share moves 30 Jun to 31 Dec 2025: Warrior +92%, Alpha +78%, Core +27%, Peabody +121%. Mine 7 grade cases on their own: slide to 86% $55.42, to 69% $44.12, none $64.72. Consensus 2027 EPS of $7.76 needs $257/mt at 69% or High Vol A at 75% on the futures. Demand: China crude steel Jan-Oct 2026 795.61 Mt (-2.8%), pig iron -3.1%, world -0.8%, India Oct +3.6% (data/steel_demand.csv); India coking coal imports from AU/US/RU Jan-Sep 33.94 -> 32.47 Mt, US 6.60 -> 7.89.
- implied_tracker.py: quarterly implied long-term price for Warrior (mine-by-mine, and the simple peer_surface method) and Alpha (simple method), all at each date's 10y plus 3.29 points. Like for like, Alpha needed $77 more than Warrior at March 2024 ($313 vs $236) and $16 more now ($274 vs $258). Alpha quarters with no LongTermDebt tag in XBRL are skipped.
- lowvol_ledger.py: quarterly output of the 46 graded mines from MSHA's mine file since 2022. Low-vol about 3 Mst a quarter throughout; total 8.88 to 11.22 Mst; low-vol share 35% to 25%; Q3 2026 2.77 Mst is the weakest since 2022Q4 (2.70). Mine 7 39-45% of low-vol.
- backtest_anchor.py (kept as a check, not evidence): implied price (dated rate) minus today's central 69% anchor at each quarter-end, Dec 2021 to Dec 2025, against the next 12 months' return. The price sat above the $229 anchor at one quarter-end (Dec 2025, -8% the next year). Today's gap $9. Uses today's curve, so it has look-ahead.
- quarterly_model.py: 2027 by quarter on that quarter's futures, tons split evenly: EBITDA $171m, $165m, $159m, $155m (by mine in the CSV); EPS $1.65, $1.55, $1.45, $1.38.
- multiples_nav.py: EV / consensus 2027 EBITDA (Warrior 5.6x, Alpha 4.7x, Core 4.4x, Peabody 2.9x, Ramaco 6.2x) and the long-term price each EV needs on the public deck with the simple method (Core $278, Warrior $287, Alpha $301, Ramaco $327, Peabody $344). Met NAVs at $214 are negative for Alpha, Peabody and Ramaco.
- lowvol_ledger.py also prints the worst case with every unclassified mine counted as low-vol: 4.92 Mst in 2022Q1, 4.79 in 2026Q3.
- bridge.py: fair value from the earlier set-up to now, one change at a time: $78.60 (futures, nine-producer anchor, full premium, no escalation) -> add Glencore $64.72 (-13.87) -> public deck $57.53 (-7.19) -> grade drift 25% $55.20 (-2.33) -> real escalation 50/50 $58.97 (+3.77).
- deal_comps.py: Whitehaven/BMA (Oct 2023) $10.9-14.0 per ton of reserves and $185-237 per annual ton; Glencore/Elk Valley ($6.93bn for 77%, Teck's $9.0bn value) and Dhilmar/Anglo ($2.3bn upfront + up to $1.575bn above a PLV-aligned $259 CPI-inflated trigger) without per-ton figures (reserves not verified). Warrior $25.0 and $347; at Whitehaven's per-annual-ton price $43.93-$55.79 a share.
- multiples_nav.py also prints the method bias: Warrior needs $252 on the mine-by-mine model and $287 on the simple method ($35). Corrected needs: Core $243, Warrior $252, Alpha $266, Ramaco $292, Peabody $309, each above its own full-cycle breakeven on the curve (Alpha $242).
- vm_blend.py: Mine 7 product quality as a blend of reserve areas. 2024 vessel 21.58% implies North Central (24.14%) at 27% with Northeast (20.61%); staying under 23% needs 32% Northeast-type coal. At its current share the Northeast (18.32 Mt) runs out in 2030; if the four unsampled areas (24.66 Mt) test like North Central the product goes over 23% that year; mined pro rata the life-of-mine average is 22.82%.
- drift_monitor.py: Mine 7 tons per underground hour (4.44 in 2022, 3.73 in 2024, 3.96 in 2026). The realization screen that used to live here is replaced by mine7_reconcile.py.
- mine7_reconcile.py: Mine 7's realization from Warrior's net price, sales mix and Asian share, with Panamax US east coast-Japan freight ($44.35/mt, Argus 20 Apr 2026) as the penalty on Asian High Vol A: 95.7% of the index in Q3 2025, 94.8% in Q3 2026. At 90% the Asian tons would have to sell less below the East Coast index than freight alone ($26.10 and $33.89 a short ton). Re-splitting the model this way gives fair value $59.94 instead of $58.27.
- what_to_believe.py: the level of each input that gives $79.54 with the rest at my central case: long-term $248/$227, High Vol A 76%, Mine 7 115%, discount rate 4.67%; and the futures strip held forever ($242.37 real after early 2028): $88.24.
- blue_creek_option.py: a second Blue Creek longwall per extra annual ton (Pacific High Vol A from 2030 for 20 years). At first-phase capital ($170 per annual ton) it needs $258 long term at 69% High Vol A ($223 at 79%); at half that, $238 ($205).
- short_mechanics.py: 9.56% of float short, 10.0 days to cover, Interactive Brokers borrow 0.26% with 750,000 shares available; a year's carry $0.53 a share before specials.
- alpha_mine_by_mine.py: Alpha valued property by property from Table 1-4 of its six FY2025 technical reports (Kepler, Aracoma, Elk Run, Kingston, Marfork, Virginia; Power Mountain has resources only), on the same public deck, High Vol A flat at 69%, 8.30%. Its enterprise value ($1,317m) needs $283 long-term coal, or $271 if loss-making properties could be shut at no cost; Warrior on the same settings needs $252. Asset retirement obligations are left out, which flatters Alpha.
- cost_curve_chart.py: turns the cost curve into step points (each producer as wide as its output, as tall as its breakeven) for the cost curve chart. Cash and full-cycle at 69% High Vol A, 149.8 Mt in all.
- value_distribution.py: the 360 weighted cases from rating_anchor.py as a cumulative distribution. Weighted median $52.82; 6.8% of the weight sits above $79.54.
- tieout.py: asserts all of the above.

## Trackers

Three of these are built to be rerun every quarter, after the 10-Qs and MSHA's quarterly file land (MSHA publishes quarterly, not monthly):

1. Cost curve: update data/cost_curve_inputs.csv with each producer's latest quarter (volume, realized price, cash cost ex-Queensland royalty, the premium low-vol average for that period, sustaining capital), then rerun cost_curve.py.
2. Implied price: add a quarter-end row to data/implied_history_inputs.csv (Warrior price, shares, cash, debt, Blue Creek spend, 10y) and data/amr_quarterly.csv (Alpha price, shares, cash, debt from XBRL), then rerun implied_history.py and implied_tracker.py.
3. Low-vol ledger: download MinesProdQuarterly.zip, rebuild data/msha_met_mines_quarterly.csv for the mine IDs in data/msha_met_mines_by_grade.csv, rerun lowvol_ledger.py.

Mine 7's coal quality: data/mine7_quality_trs.csv holds what the technical report says. When a new report comes out with the 10-K, update it and rerun cross_checks.py for the dollar effect.

## Sources

- Glencore 2026 half-year results presentation (steelmaking coal FY2026 guidance): https://www.glencore.com/.rest/api/v1/documents/static/a8dfc8ac-480f-46d8-bbf3-ede5686cba20/20260805+GLEN+2026+Half-Year+Results+Presentation.pdf
- Glencore half-year production report 2026: https://www.glencore.com/.rest/api/v1/documents/static/e44bf57f-8768-4b27-8a33-39087d02d00a/GLEN_2026-H1ProductionReport.pdf
- Steel output: data/steel_demand.csv has each source.

- Alpha quarterly cash, LongTermDebt and shares: SEC XBRL companyconcept API, CIK 1704715.
- MSHA quarterly mine production: https://arlweb.msha.gov/OpenGovernmentData/DataSets/MinesProdQuarterly.zip

- Warrior Met Coal Q3 2026 10-Q: https://www.sec.gov/Archives/edgar/data/1691303/000119312526447481/hcc-20260930.htm
- Q3 2026 earnings release (8-K exhibit 99.1): https://www.sec.gov/Archives/edgar/data/1691303/000119312526447189/hcc-ex99_1.htm
- 2025 10-K (reserves by mine, Blue Creek resources, federal lease reserves, reserve price deck): https://www.sec.gov/Archives/edgar/data/1691303/000119312526048914/hcc-20251231.htm
- MSHA Mine Data Retrieval System, quarterly production and mine files (Mine No. 4 0101247, Mine No. 7 0101401, Blue Creek Mine No. 1 0103448): https://arlweb.msha.gov/OpenGovernmentData/DataSets/MinesProdQuarterly.zip and https://arlweb.msha.gov/OpenGovernmentData/DataSets/Mines.zip
- Mine No. 7 technical report summary (exhibit 96.1, FY2024 10-K): https://www.sec.gov/Archives/edgar/data/1691303/000169130325000010/exhibit961-123124.htm
- Mine No. 4 technical report summary (exhibit 96.2, FY2025 10-K): https://www.sec.gov/Archives/edgar/data/1691303/000119312526048914/hcc-ex96_2.pdf
- Blue Creek technical report summary (exhibit 96.3, FY2022 10-K): https://sec.gov/Archives/edgar/data/1691303/000169130323000010/exhibit963finalsecbcrepo.htm
- 10-Ks for reserve history: FY2021 https://www.sec.gov/Archives/edgar/data/1691303/000169130322000006/hcc-20211231.htm, FY2022 https://www.sec.gov/Archives/edgar/data/1691303/000169130323000010/hcc-20221231.htm, FY2023 https://www.sec.gov/Archives/edgar/data/1691303/000169130324000008/hcc-20231231.htm, FY2024 https://www.sec.gov/Archives/edgar/data/1691303/000169130325000010/hcc-20241231.htm
- Q4 and full-year 2025 release (2025 actuals for the backtest): https://investors.warriormetcoal.com/news-releases/2026/02-12-2026-210612180
- KPMG Coal price and FX market forecasts, September/October 2026: https://assets.kpmg.com/content/dam/kpmgsites/au/pdf/2026/coal-price-fx-market-forecast-september-october-2026.pdf.coredownload.inline.pdf
- Resources and Energy Quarterly September 2026 (Table 1.2, premium hard coking coal fob East Coast): https://www.industry.gov.au/sites/default/files/2026-10/resources-and-energy-quarterly-september-2026.pdf
- Alpha Metallurgical Resources Q3 2026 release: https://www.sec.gov/Archives/edgar/data/1704715/000170471526000041/pressrelease9302026.htm
- KPMG Coal price and FX market forecasts, June/July 2026 (earlier edition): https://assets.kpmg.com/content/dam/kpmgsites/au/pdf/2026/coal-price-fx-market-forecast-june-july-2026.pdf.coredownload.inline.pdf
- BLM notice of intent, Federal Register 30 Apr 2024 (FR Doc. 2024-09222): https://docs.regulations.justia.com/entries/2024-04-30/2024-09222.pdf
- Alpha Metallurgical Resources FY2025 technical reports: https://www.sec.gov/Archives/edgar/data/1704715/000170471526000010/
- MSHA accident and violation files: https://arlweb.msha.gov/OpenGovernmentData/DataSets/Accidents.zip and https://arlweb.msha.gov/OpenGovernmentData/DataSets/Violations.zip
- Westpac Commodity Forecasts, November 2026 (quarterly premium low-vol forecasts to Sep 2030): https://library.westpaciq.com.au/content/dam/public/westpaciq/secure/economics/documents/aus/2026/11/Westpac%20Commodity%20Forecasts%20November%202026.pdf
- Mine No. 7 technical reports for end-2021 and end-2022: https://www.sec.gov/Archives/edgar/data/1691303/000169130322000006/exhibit961technicalrepor.htm and https://www.sec.gov/Archives/edgar/data/1691303/000169130323000010/exhibit961finalsecmine7r.htm
- 10-year breakeven inflation: https://fred.stlouisfed.org/series/T10YIE
- Q1 2026 release (Blue Creek total spend $1,022.9m): https://investors.warriormetcoal.com/news-releases/2026/04-30-2026-210602201
- Q3 2025 release (Blue Creek budget $995m to $1.075bn): https://www.businesswire.com/news/home/20251105516231/en/Warrior-Reports-Third-Quarter-2025-Results-and-Updates-Outlook
- Ramaco Resources Q3 2026 10-Q (Rare Earths and Critical Minerals segment, why I leave Ramaco out of the peers): https://www.sec.gov/Archives/edgar/data/0001687187/000110465926122070/metc-20260930x10q.htm
- Earlier quarters: the 10-Qs, 10-Ks and release exhibits on EDGAR under CIK 1691303
- Index levels by quarter: Warrior's earnings calls, Q1 2024 to Q3 2026
- S&P Global on Q3 met coal: https://www.spglobal.com/energy/en/news-research/latest-news/metals/102126-trade-review-asian-met-coal-market-enters-q4-seeking-support-beyond-chinas-q3-rally
- Australian government price forecast, Resources and Energy Quarterly September 2026: https://www.industry.gov.au/publications/resources-and-energy-quarterly-september-2026
- EIA Quarterly Coal Report, current tables (Tables 11, 12, 15): https://www.eia.gov/coal/production/quarterly/
- EIA Quarterly Coal Report archive issues, 2017 to Q1 2026 (one PDF per quarter, e.g. Q4 2025): https://www.eia.gov/coal/production/quarterly/archive/012125q4.pdf
- China's 15% tariff on US coking coal (S&P Global, 4 Feb 2025): https://www.spglobal.com/commodity-insights/en/news-research/latest-news/metals/020425-china-imposes-15-tariff-on-us-coking-coal-sets-export-control-on-critical-minerals
- Total duty on US met coal at 28% (S&P Global, 5 Nov 2025): https://www.spglobal.com/energy/en/news-research/latest-news/metals/110525-china-keeps-tariffs-on-us-met-coal-unchanged-after-latest-adjustments
- White House fact sheet, 25 Sep 2026 (China to import at least 10 Mt of US coal in 2027 and 2028): https://www.whitehouse.gov/fact-sheets/2026/09/fact-sheet-president-donald-j-trump-advances-a-fair-and-reciprocal-relationship-with-china-while-hosting-historic-state-visit/
- Coal tariff-reduction framework, not yet in force (Hellenic Shipping News, 30 Sep 2026): https://www.hellenicshippingnews.com/china-confirms-tariff-reduction-framework-for-us-coal-imports/
- China tariff commission notice, 9 Nov 2026 (24% add-on suspended two more months): https://www.mof.gov.cn/en/Policies/202611/t20261119_4005010.htm
- China coking coal imports by origin, October 2026 (GMK Center): https://gmk.center/en/news/china-cut-its-coking-coal-imports-by-6-m-m-in-october/
- Shanxi mine suspensions (Sxcoal, 28 Sep 2026): https://en.sxcoal.com/news/detail/2104741811648143361
- Qinyuan disaster and restarts (BigMint, 12 Jun 2026): https://www.bigmint.co/insights/detail/china-stricter-safety-checks-re-suspend-coking-coal-mines-in-shanxi-759390
- Alpha Metallurgical Resources Q3 2026 release: https://www.sec.gov/Archives/edgar/data/1704715/000170471526000041/pressrelease9302026.htm
- China Import List, 30-for-30 framework (USTR, 27 Sep 2026; coking coal is no. 1229): https://ustr.gov/sites/default/files/files/Press/Releases/2026/092726%2030-30%20China%20Import%20List%20with%20Unofficial%20English%20Translation%20Description.pdf
- U.S.-China Board of Trade release (27 Sep 2026): https://www.whitehouse.gov/releases/2026/09/u-s-china-board-of-trade/
- Braumiller Law Group on rates and timing: https://www.braumillerlaw.com/u-s-china-30-for-30-tariff-lists-are-out-but-rates-and-timing-are-not/
- Longview mine evacuation (WV MetroNews, 12 Aug 2026): https://wvmetronews.com/2026/08/12/longview-mine-in-barbour-county-evacuated-after-carbon-monoxide-scare/
- Al Jazeera, 4 Feb 2025 (China's 15% on US coal was retaliation for the US 10% fentanyl tariff): https://www.aljazeera.com/economy/2025/2/4/china-retaliates-with-tariffs-on-us-goods-after-trumps-move
- CRS Legal Sidebar on the 20 Feb 2026 Supreme Court IEEPA ruling: https://www.everycrsreport.com/files/2026-02-23_LSB11398_fc8005c048e8dfa7ee66c828dab240a29d0b979e.html
- National Coal Council, Coal Exports report, 21 Jul 2026 (92% drop; duties of 28-31% remain in place): https://nationalcoalcouncil.energy.gov/ncc/sites/default/files/studies/2026/NCC_Coal%20Exports%20Report.pdf
- Platts consultation on Atlantic met coal assessments (15 Jun 2026): https://www.spglobal.com/energy/en/pricing-benchmarks/our-methodology/subscriber-notes/061526-platts-consults-on-atlantic-metallurgical-hard-coking-coal-assessments
- Platts proposal (13 Oct 2026): https://www.spglobal.com/energy/en/pricing-benchmarks/our-methodology/subscriber-notes/101326-platts-proposes-to-update-methodology-specifications-of-its-atlantic-metallurgical-coal-assessments-effective-jan-4-2027
- Platts updated proposal (4 Nov 2026): https://www.spglobal.com/energy/en/pricing-benchmarks/our-methodology/subscriber-notes/110426-platts-updates-proposal-for-methodology-specifications-of-atlantic-metallurgical-coal-assessments
- Freight, Metal Expert Coal Prices and Trends (25 Jul 2025): https://coaltrendsglobal.com/attach/4965953C517EEE07C2258C3B0045AFDD/$FILE/Coal%20Prices%20and%20Trends_25072025.pdf
- Freight, Argus Coal Daily sample issue (20 Apr 2026): https://www.argusmedia.com/-/media/project/argusmedia/mainsite/english/documents-and-files/sample-reports/argus-coal-daily.pdf
- The Coal Trader on High Vol A oversupply (May 2026): https://thecoaltrader.substack.com/p/pretty-wild-how-mid-vol-affects-low
- India Ministry of Commerce, TradeStat monthly import database (commodity-wise all countries, ITC-HS 27011910): https://tradestat.commerce.gov.in/meidb/commodity_wise_all_countries_import
- Westpac Commodities Update, November 2026 (October PLV average, Q4 forecast): https://www.westpaciq.com.au/economics/2026/11/commodities-update-november-2026
- DrillTape, 25 Nov 2026 (PLV $258.50 on 17 Nov): https://drilltape.com/commodities/coking-coal-above-250-thermal-exports-surge/
- Seeking Alpha consensus estimates and enterprise values for HCC, AMR, CNR, METC, BTU, seen 11 Dec 2026 (Seeking Alpha symbol pages)
- Matt Warder on US met coal indices and Blue Creek: https://thecoaltrader.substack.com/p/platts-us-met-coal-pricing-damages
- 10-year Treasury: https://fred.stlouisfed.org/series/DGS10
- Equity risk premium: https://pages.stern.nyu.edu/~adamodar/New_Home_Page/home.htm

- KPMG survey archive: https://assets.kpmg.com/content/dam/kpmgsites/au/pdf/2024/coal-price-fx-market-forecast-december-2023-january-2024.pdf , https://assets.kpmg.com/content/dam/kpmgsites/au/pdf/2025/coal-price-fx-market-forecast-december-2024-january-2025.pdf , https://assets.kpmg.com/content/dam/kpmgsites/au/pdf/2026/coal-price-fx-market-forecast-december-2025-january-2026.pdf.coredownload.inline.pdf
- Resources and Energy Quarterly December 2025 (2024 and 2025 actuals, Table 4.2): https://www.industry.gov.au/sites/default/files/2025-12/resources-and-energy-quarterly-december-2025.pdf
- Ramaco Q3 2026 results (8-K exhibit 99.1): https://www.sec.gov/Archives/edgar/data/0001687187/000110465926121974/metc-ex99d1.htm
- Prices, market caps and 24-month betas: Seeking Alpha, 10 Dec 2026 closes

- SGX TSI FOB Australia Premium Coking Coal futures, as displayed on TradingView 11 Dec 2026: https://www.tradingview.com/symbols/SGX-ACF1!/contracts/
- Peabody Q3 2026 results (8-K exhibit 99.1): https://www.sec.gov/Archives/edgar/data/0001064728/000106472826000067/btu8k20261104ex991.htm
- Core Natural Resources Q3 2026 results (8-K exhibit 99.1): https://www.sec.gov/Archives/edgar/data/0001710366/000171036626000067/cnrq32026er-exhibit991.htm
- Coronado Q3 2026 10-Q (why it's excluded): https://www.sec.gov/Archives/edgar/data/0001770561/000156276226000132/Form10q2026q3.htm
- Ramaco Q2 2026 10-Q cover share count: https://www.stocktitan.net/sec-filings/METC/10-q-ramaco-resources-inc-quarterly-earnings-report-72a617e7abfd.html
- Older KPMG editions: https://assets.kpmg.com/content/dam/kpmgsites/au/pdf/2016/coal-price-fx-consensus-forecast-december-2015-january-2016.pdf , https://assets.kpmg.com/content/dam/kpmgsites/au/pdf/2017/coal-price-fx-consensus-forecast-december-2016-january-2017.pdf , https://assets.kpmg.com/content/dam/kpmgsites/au/pdf/2020/coal-price-fx-consensus-forecast-december-2019-january-2020.pdf , https://assets.kpmg.com/content/dam/kpmgsites/au/pdf/2021/coal-price-fx-market-forecast-december-2020-january-2021.pdf
- 2021 annual price: https://www.industry.gov.au/sites/default/files/minisite/static/8f915ab4-c06d-41cf-98ee-5bc628230bdc/resources-and-energy-quarterly-september-2022/documents/Resources-and-Energy-Quarterly-September-2022-Met-Coal.pdf
- Grades: Warrior Mine 7 TRS https://www.sec.gov/Archives/edgar/data/1691303/000169130325000010/exhibit961-123124.htm , Mine 4 TRS https://sec.gov/Archives/edgar/data/1691303/000169130323000010/exhibit962finalsecmine4r.htm , Alpha FY2024 10-K https://www.sec.gov/Archives/edgar/data/1704715/000170471525000010/amr-20241231.htm , Kepler TRS https://www.sec.gov/Archives/edgar/data/1704715/000170471523000010/finalkeplertswithappendi.htm , Virginia TRS https://www.sec.gov/Archives/edgar/data/1704715/000170471525000010/finalvirginiapropertiest.htm , Arch FY2020 10-K https://sec.gov/Archives/edgar/data/1037676/000155837021000957/arch-20201231x10k.htm , Leer South TRS https://www.sec.gov/Archives/edgar/data/1037676/000155837024001229/arch-20231231xex96d2.htm , Buchanan TRS https://www.sec.gov/Archives/edgar/data/1770561/000156276225000021/ex962.htm

- Cost curve sources: BHP operational review FY2026 https://www.bhp.com/-/media/documents/media/reports-and-presentations/2026/260716_bhpoperationalreviewfortheyearended30june2026.pdf , Whitehaven Sep 2026 quarter https://announcements.asx.com.au/asxpdf/20261023/pdf/075nzzhc9xpcnl.pdf , Stanmore half-year 2026 https://bulletin.webull.com/qbd/announcement/20260824/499500056/fb9fab400a3e39a4ae37cd60aac5300e.pdf , Coronado Q3 2026 10-Q (above), Peabody, Warrior, Alpha, Core, Ramaco Q3 2026 releases (above)
- Past enterprise values: Seeking Alpha historical closes; SEC XBRL https://data.sec.gov/api/xbrl/companyconcept/CIK0001691303/us-gaap/CashAndCashEquivalentsAtCarryingValue.json and LongTermDebt.json and dei EntityCommonStockSharesOutstanding.json; Blue Creek spend from the FY2022-FY2024 releases https://www.sec.gov/Archives/edgar/data/1691303/000169130323000009/exhibit-99112312022.htm , https://www.sec.gov/Archives/edgar/data/1691303/000169130324000007/exhibit-99112312023.htm , https://www.sec.gov/Archives/edgar/data/1691303/000169130325000009/exhibit-99112312024.htm
- 2018-2020 annual prices derived from Warrior's FY2019 and FY2020 releases: https://investors.warriormetcoal.com/news-releases/2020/02-19-2020-210459543 , https://www.businesswire.com/news/home/20210224005845/en/
- Futures liquidity and September curve: https://www.tradingview.com/symbols/SGX-ACF1!/ , https://thecoaltrader.substack.com/p/coking-coal-rally-accelerates-as

- Queensland coal royalty rates: https://qro.qld.gov.au/royalty/calculate-mineral/rates/ and ruling MRA001.5 https://qro.qld.gov.au/resource/mra001/
- Ten-year Treasury yields: FRED DGS10 https://fred.stlouisfed.org/series/DGS10 (data/fred_dgs10.csv)
- Quarterly cash, debt and shares: SEC XBRL companyconcept endpoints for CIK 0001691303

## Things to be careful with

- The own-history vote (25.74%, Warrior's 2017-2021 median free cash flow yield) asks for the yield holders got before the Blue Creek build. It isn't stuck on SELL: it turns HOLD below $40.37, where the stock traded in mid-2023.
- Sustaining capital per ton: Warrior from sustaining guidance; Alpha, Core and Peabody from total capex guidance (allocated by revenue for Core and Peabody); Stanmore and Coronado from total capex; BHP, Whitehaven and Ramaco proxied.

- Cost curve: nine listed producers only (no Canada, Russia, Mongolia, Mozambique or private US); periods differ (FY2026, H1 2026, Q3 2026); BHP's unit cost is guidance top end restated for FX and its royalty basis is my assumption; BHP and Stanmore royalties at Whitehaven's 12%; Whitehaven's cost is a group figure; Coronado's cost is my division of segment cash costs by saleable tons. Costs fall with price (royalties, diesel), so the curve isn't fixed.
- Implied history uses today's mine plan, costs and 8.30% at every date, and the final Blue Creek cost with hindsight. It shows how the market's coal assumption moved, not what it modelled.
- One discount rate (8.30%) runs through the valuation and the peer ranking; the 9.9% from Seeking Alpha's 24-month beta is a sensitivity only.

- The futures are thin and I only use contracts through March 2028; after that the screen shows the same price every month. One source, read on one day.
- Peer surface: the level depends on the discount rate (at 8.30% Warrior's falls from $302 to $288); the ranking is the robust part, and Core, Warrior and Alpha are within $20 of each other. Core's and Peabody's met reserves aren't checked (20 years assumed). Core's marine terminal is left out of its non-met value and its ARO isn't checked, which pushes its met number up. Ramaco's capex per ton is my assumption.
- Coronado is excluded: going-concern note, fully drawn credit facility, negative 9M 2026 EBITDA.
- Grades: Leer and Beckley come from Arch's 2020 10-K as summarised, not a verbatim read; Leer South's TRS says only "high-volatile". 17 of 46 mines are not classified.
- The broker record has gaps: no primary-source annual averages for 2022-2023 or before 2021.


- The mix and capture rate are my reconstruction. Warrior doesn't publish realized price by mine or by grade, so I assume both grades realize the same share of their index.
- Index levels come from what management read out on the calls, in short tons. Some quarters only gave a relativity, not a level, so there are gaps in data/index_prices_from_calls.csv.
- The cost line in the model (fixed cost plus 10% of price for royalties and similar) is a judgement call. The fitted slope in cost_and_subsidy.py is too noisy to use.
- The "own history" discount rate is the median free cash flow yield from 2017 to 2021, before Blue Creek. That's a different company, which is part of why it votes SELL.
- The EIA export price is an f.a.s. value averaged over every grade the US ships, so it is a basket, not an index. The China link to High Vol A is my reading of volumes and prices, not anyone's sales book.
- EIA quarterly figures get revised. I use the latest issue that covers each quarter, so a quarter can differ slightly from the first print.
- PLV for the export ratio comes from Warrior's calls where they read it out, otherwise the 10-Q figure converted to short tons.
- The $43.40 duty is 28% of the FOB index price. China charges duty on landed value, so this is a floor; I don't add a freight number because I couldn't verify one for the Gulf to China route.
- The Pacific netback is backed out, not disclosed. It assumes Mine 7 realizes PLV, Atlantic High Vol A realizes the index and Pacific tons are all High Vol A; the sensitivity file shows how far it moves. Comparing it with published freight is a consistency check only; the freight quotes compared like for like are the same Metal Expert table (Jul 2025, Panamax).
- The 50/50 weight in scenario_valuation.py and the 25/50/25 scenario weights are my judgement.
- The three-statement model is deliberately simple: working capital is held flat, tax at 14%, net interest from guidance, no buybacks or further specials. It exists to tie EPS, cash and the balance sheet together, not to forecast them precisely.
- India's landed price for US coking coal is an average across all US grades and sellers. It can't isolate Warrior's cargoes.
- Peer multiples use Seeking Alpha enterprise values as displayed on 11 Dec 2026, which may lag the last close by a day.
- The Q4 benchmark assumption ($255/mt) sits between Westpac's October average and its Q4 forecast; the PLV quotes come from different assessors.
- The Mobile district includes some coal that isn't Warrior's. EIA revises quarters, so I use the Q2 2026 report's year-to-date columns for the H1 comparison.
- The 76% odds are a straight line between two valuations. It's a way to read the price, not a probability model.
- The share price is a December 10 close and will move.

- Run rates are MSHA production, not sales, over the last four quarters. Production and sales differ quarter to quarter with inventory.
- I don't add the ~48 Mt of federal lease reserves on top of the 179.3 Mt. The Mine No. 4 report says the leases added about 15 Mt to Mine 4, and Blue Creek's reserves jumped in 2025, so they look to be inside the total already.
- The technical report summaries I could read were cut off before their yearly production, cost and cash flow tables, so I use their headline plans, prices and NPVs only. Their NPVs are for reserve classification, use escalating prices and exclude corporate costs.
- The real discount rate uses 10-year breakeven inflation as the inflation that prices and costs would otherwise grow at.
- Blue Creek's cash cost is a bound, not a disclosure. The share of Q3 tons it supplied (37.5% of production in MSHA data, up to 45%) is partly my estimate, and so is the $18 cost gap I use in the mine model (the low end of the bound).
- The idling rule (a mine that loses cash after capex stops for the year once Mine 7 is gone) is a simplification. Real mines don't switch on and off by the year.
- Coronado isn't in the peers because I couldn't get its consensus and enterprise value from the same source as the others.
- The Q4 High Vol A price ($158) is my assumption. I couldn't find a Q4 average from a source I can cite.

- KPMG's survey covers hard coking coal without splitting grades. robustness.py tests the lower-grade reading. Each broker gets equal weight. Westpac (Nov 2026) and spot are checks, not weighted.
- The 25/50/25 Mine 7 weights are a judgement centred on its 2022-2025 replacement rate.
- Mine 4 comes out negative because of my cost split; Warrior's own Mine 4 report shows it profitable on a much higher price deck. Treat it as roughly zero.
- The technical reports I could read were cut off before their yearly tables.
- Mine 7's grade weighting (25% on a slide to 86%) is a judgement. The full technical report (read in a browser) has the yearly production schedule and reserves by area, but not which area is mined when, so 2030-2033 is my assumption. Its engineer says degradation isn't anticipated and the PLV basis holds; it also says placement is expected to move to high-vol in the North area.
- The public deck is a median of four public views. I don't have a commodity team's deck.
- The central anchor is the 90th percentile of ten listed producers. The stress tests bracket it both ways: Mongolia as a low bound and 15 Mt of missing high-cost tons (private US mines, Russia) as a high bound, a size I picked, not measured.
- Real cost escalation (0% and 1% a year, 50/50) moves the anchor and Warrior's own costs together, from 2031 only (to 2030 the public deck's forecasters set prices).
- The probability uses weights on the anchor's percentile and sample that are my judgement; they're used only for that number, not for fair value.
- vm_blend.py's 23% line is my working threshold, not a market rule; four of six reserve areas have no published quality.
- drift_monitor.py's level is biased low; use the trend. Blue Creek's second longwall cost and tons aren't published; the first-phase cost per annual ton is a proxy.
- The 12-month target uses Warrior's own current multiple; the peer median is lower. Consensus EBITDA, EV and short interest are Seeking Alpha figures seen 11 Dec 2026. Borrow cost is the Interactive Brokers rate (0.26% a year, iborrowdesk, 11 Dec 2026).
- Deal comps: reserves and output for Elk Valley and Anglo's assets aren't verified, so no per-ton numbers for those deals. Whitehaven's assets are mostly not premium low-vol.
- Glencore's cost is FOB unit cash cost guidance with no royalty split given; I treat it as all-in. Its sustaining capital is total EVR capex guidance (includes growth). Its Australian tons are treated the same as Elk Valley.
- The Mongolia test is a bound, not a cost estimate: Mongolian coal goes to China by land and doesn't price off the seaborne index.
- The grade-drift cases are my construction. The technical report says volatiles could rise and the North area is expected to move to high-vol placement, but it gives no price path; I picked 2030-2033 and the 86%/69% end points.
- implied_tracker.py runs today's operating base backwards. Alpha still had thermal coal and a different cost base in 2021-22, so its early points are rough. The two lines are comparable with each other, not with broker numbers.
- The low-vol ledger applies today's grade labels to every quarter since 2022.
- Insiders: I read the CEO's January 2026 Form 4 (100,000 shares at a $100.31 weighted average, 10b5-1) and the chief accounting officer's 10,000 at $100. I did not read every Form 4 filed in 2026.

## Before posting

Refresh on the day: the close (data/market_inputs.csv and peer_surface_inputs.csv), the SGX curve (data/forward_curve.csv), Seeking Alpha consensus for Q4 2026 and 2027 (data/consensus_and_peers.csv), short interest and volume (data/short_data.csv) and the Interactive Brokers borrow fee. Rerun every script and tieout.py. If the close moves more than a few dollars, the target, expected return and every price-dependent figure in the post change with it.

## What changed

- 11 Dec 2026: added cost_curve_chart.py and value_distribution.py, and rating_anchor.py now writes every weighted case to results/value_distribution.csv. Chart data only; no number in the post changes.
- 11 Dec 2026: added alpha_mine_by_mine.py (a like-for-like peer check; it doesn't change Warrior's numbers).
- 11 Dec 2026: model frozen for publication. Any later change goes here with a date and its effect on fair value and the target.

## Corrections

- 11 Dec 2026: an earlier realization screen put Mine 7 at 60-82% of the index because it priced every High Vol A ton at the East Coast relativity and ignored freight on Asian sales. Done properly (mine7_reconcile.py) it's about 95%. The 12-month target now averages the multiple view with the DCF rolled forward, because the multiple alone is biased down for a cyclical.

- 11 Dec 2026: a draft described Dhilmar's upfront payment as covering coal below the level Warrior's price needs; it's the other way round (the earnout starts at about $259, Warrior needs about $255). Real escalation now starts in 2031 for both prices and costs; that took fair value from $58.97 to $58.27.

- 11 Dec 2026: an earlier draft valued off the median of 12 anchors that mixed stress tests into the base, and used the DCF rolled forward as the 12-month target. The base is now the 90th percentile with real escalation cases, and the target is a multiple. bridge.py shows the steps.

- 11 Dec 2026: an earlier draft said India's coking coal imports fell 4%; that was only three origins (Australia, US, Russia) from TradeStat. Major-port imports from all origins rose 9.3% in Apr-Nov (Indian Ports Association). Mongolia's bound now uses all 90 Mt of 2025 coal exports from the Ministry of Economy and Development rather than a secondary coking-coal figure.

- 11 Dec 2026: the cost curve added US short tons to metric tons. Fixed (it moved the anchors by $1 or less). An earlier draft called Q3 2026 the lowest low-vol quarter since 2022; 2022Q4 was lower (2.70 vs 2.77 Mst).

- 11 Dec 2026: earlier versions used $79.09 for Warrior's 10 Dec close, which was a dividend-adjusted figure. The actual close was $79.54. Rating unchanged; the implied rate and expected return moved slightly.

