# Final comparison | Local voltage monitoring

Scheduled-only polling had the highest mean freshness (98.41%). Credit RR with three random-access RUs reached 98.17%. Across the three external comparisons, the adjusted intervals for Credit RR all included zero. These data establish neither superiority nor equivalence.

BSR backlog gained the most from using one exchange’s reports (+1.59 percentage points), yet its absolute freshness was 78.43%. The size of the information benefit and the level of service answer different design questions.

All three comparators exceeded BSR backlog in all 20 pairs. Report-bearing transmissions often overlapped data. For backlog, 165.63 of 185.24 ms overlapped other traffic, leaving 19.61 ms exclusive. This does not establish how much airtime could be saved by omitting a poll.

The backlog effect persisted under the secondary sign-flip check. Its acquired-minus-omitted difference was −0.47 points (pointwise 95% interval −1.76 to 0.81). No case for increasing polling frequency follows from the benefit of applying information already received.


The time threshold is important. At 80 ms, all five acquired responses attained at least 99.87% freshness. At 40 ms, the two backlog A–W gains remain positive in the original immediate and deferred V2 tests. The other four immediate rules had intervals spanning zero. The single-category discovery adaptation cannot test access-category prioritization. All acquired rules reached 100% detection within 80 ms. No extra detected events or field-level reliability can be inferred. The exploratory difference in immediate report-use benefits (backlog minus Credit RR) was +1.414 points with an unadjusted paired 95% interval [0.397, 2.431].

The original 24 packet contrasts and V2 four monitoring contrasts were independently recalculated from their seed-level tables. The percentage-point gains of 4.94 and 6.81 describe initial packet delivery in the earlier 60-station workload. They are not estimates of voltage freshness in these new experiments. Counts comprise 480 original runs, 180 pilot runs, 480 V2 runs and 180 additional runs. The 300-row immediate comparison is a subset of these 1,320 branches. Seed reuse and paired arms rule out treating the total as the number of independent replicates.

See IJEPES_Benchmark.html, analysis/between_rules.csv, analysis/sensitivity.csv, analysis/airtime.csv, analysis/effects.csv and README.md for estimates, code and sources.
