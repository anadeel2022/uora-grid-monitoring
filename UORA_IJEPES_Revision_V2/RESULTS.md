# Report use and voltage monitoring | V2

The core experiment compares applying a selected exchange's decoded queue information (A) with withholding it while retaining the exchange (W). The outcome is the percentage of monitored bus-milliseconds during the first 80 ms of a disturbance with a sample aged at most 40 ms. Each run contributes 32 × 80 observations aggregated into one percentage. The inferential unit is the seed. The chosen freshness limit corresponds to two reporting periods in the core scenario. It is an experimental criterion for local monitoring.

| Rule and application | A (%) | W (%) | Omitted N (%) | A−W (percentage points) | Simultaneous 95% interval |
|---|---:|---:|---:|---:|---:|
| Credit RR, immediate |98.166|97.994|98.385|0.172|−0.211 to 0.555|
| Credit RR, deferred |95.371|95.039|95.883|0.332|−0.126 to 0.790|
| BSR backlog, immediate |78.430|76.844|78.904|1.586|0.289 to 2.882|
| BSR backlog, deferred |66.957|65.689|66.943|1.268|0.154 to 2.381|

The two backlog contrasts correspond to 40.6 and 32.45 additional fresh bus-milliseconds per event on average, out of 2,560. Under immediate application the mean gain was 1.93 points for PV reductions and 1.24 for load increases. Removing one seed at a time retained positive mean gains (1.32–1.74 points immediate, 1.00–1.38 deferred). These subdivisions are descriptive. At an 80 ms freshness limit the backlog gains shrink to 0.10 and 0.24 points. Only the four prespecified contrasts have multiplicity-adjusted intervals.

## Interpretation for revision

The largest marginal value of the selected report occurred with backlog ordering, while credit RR had greater absolute freshness. Immediate credit RR had 98.17% freshness and 0.00755 p.u. voltage RMSE compared with 78.43% and 0.00902 p.u. for immediate backlog in A. In the latter case using the report reduced mean voltage RMSE by 0.000317 p.u. versus W (exploratory pointwise 95% interval for the reduction 0.000074 to 0.000560 p.u.). Immediate backlog achieved 100% first-event detection within 80 ms under A, W and N. The freshness gain did not yield additional detected excursions there.

For immediate and deferred backlog the A−N freshness differences are −0.475 and +0.014 points. Both exploratory intervals span zero. Omitting the exchange changes service opportunities. The findings therefore support a benefit from using information once acquired only under the specified conditions. They do not justify more polling, reduced overhead or a broad reliability claim.

The 20 dispersed controls preserve packet counts while changing sampling times. Relative to core immediate backlog A, mean voltage RMSE increases by 0.00123 p.u. despite mean freshness changing by only +0.74 points. Sampling close to electrical transitions matters for reconstruction. A comparison that changes sampling times cannot isolate congestion alone.

Use these data alongside the original packet-cohort results. The submitted 4.94 and 6.81 point effects concern outstanding packets under different synthetic on/off workloads. Neither transfers numerically to voltage monitoring. The five steady states, local radio model, ideal sensing and short synthetic episodes limit external validity. Results concern telemetry and do not demonstrate protection, stability or field performance.

## Validation and sensitivity

All 480 V2 runs passed independent reconstruction checks. All 160 triplets passed matching, and A versus W changed the grant sequence in 134. Mean pre-exchange detection across core runs fell to 19.72% for PV-first and 17.09% for load-first scenarios. V1 and V2 differ in disturbance profiles as well as timing. Twenty-four raw initial-cohort flags were corrected at the strict deadline boundary. These corrections did not enter the primary outcome.

Across the 20 joint stress cases with immediate backlog A, mean first-window freshness was 65.40%, detection within 80 ms was 94.10% and combined timely packet delivery was 70.54%. The 20-to-2 dBm uniform power comparison yielded identical acquired-arm performance. Reducing only eight uplink transmitters to −6 dBm gave 77.64% versus 78.43% freshness, a difference of −0.79 points (exploratory 95% interval −1.80 to 0.21). All buses still contributed observations. This is a power imbalance test, without demonstrated loss of coverage. No claim of robustness to fading or interference follows.
