## Figure 1. System model and electrical monitoring path

The submitted network and scheduling blocks are retained. Panel (a) illustrates the reference allocation of three random-access resource units and original traffic. Panel (b) shows report handling. Panel (c) extends the model to 32 monitored buses on a 33-bus feeder. Bus numbering starts at 1. The diagram uses the core reporting periods. Electrical states generate telemetry with no feedback to grid control.

## Figure 2. Timely delivery for fixed packet cohorts

The upper row shows the original workload means over 20 seeds. The lower row groups monitoring runs by first event, ten seeds per group. Both disturbances occur in each monitoring run. Initial packets were outstanding at the reference time. Later arrivals were enrolled for 320 ms above and 640 ms below. Combined pools packets within each seed. I and D denote immediate and deferred application. Intervals are pointwise 95% t intervals. Axis ranges differ between rows.

## Figure 3. Report-use effects across the two experiments

A, W and N denote acquired, withheld and omitted reports, respectively. Left, the original initial-cohort effects for the 60-station workloads. Right, the share of bus-time with a reading aged at most 40 ms in the first 80 ms of a disturbance. A minus W retains the exchange and uses separate simultaneous 95% families of 24 and four contrasts. A minus N includes physical omission and uses pointwise 95% intervals. Each contrast uses 20 paired seeds. I is immediate and D is deferred. The two endpoints differ.

## Figure 4. How quickly does the gateway track a voltage change?

Mean absolute voltage error across 32 buses and ten paired traces per first disturbance, with immediate application in the acquired arm. Each millisecond compares the newest received sample with the feeder solution. The traces use abrupt, quasi-static steps. Declining error reflects measurement updates at the gateway, not physical voltage recovery. This time-resolved analysis is descriptive.

## Figure 5. Five polling and scheduling configurations on matched traces

Immediate application in the acquired arm, with means and pointwise 95% intervals over 20 seeds. Freshness (sample age at most 40 ms) and voltage RMSE cover the first 80 ms. Reporting airtime excludes overlap with other transmissions during the 720 ms accounting window. It does not estimate recoverable capacity. The buffer-aware comparator adapts the polling order to a single access category. The intervals describe each configuration separately.

## Figure 6. How sensitive is the report benefit to the freshness limit?

Acquired minus withheld for the same 20 monitoring seed pairs. The prespecified 40 ms limit equals two routine reporting periods and uses the four-test simultaneous intervals. Other limits are exploratory with pointwise intervals. Horizontal offsets separate markers. The comparison holds the MAC lifetime and simulation traces fixed. The 40 ms criterion is an experimental choice, not an industry standard.

## Figure 7. Monitoring and delivery across 20 joint stress cases

Each point represents one configuration and seed for immediate backlog ordering in the acquired arm. Offered payload is averaged over the 640 ms enrollment interval. Freshness (sample age at most 40 ms) uses the first 80 ms and delivery uses the combined packet cohorts. Station count, sensor redundancy, packet size, reporting period and power vary jointly. The scatter shows the tested range and cannot isolate a density or load effect.

## Figure 8. Reporting time and concurrent transmissions

The original 60-station rows average 40 runs per arm across both traffic families over 400 ms. Monitoring rows average 20 runs per arm over 720 ms. Gross time is the union of BSRP and QoS Null intervals. Exclusive time excludes concurrent non-report transmissions. Scales differ. I denotes immediate and D deferred application.

## Figure S1. Why the original packet effects differ across traffic patterns

Original 60-station experiment, immediate application. Panel (a) counts initial packets timely only with or only without the selected updates. Panel (b) averages within-seed delivery differences, with simultaneous 95% intervals across the original 24 tests. Under burst/recovery with backlog ordering, gains and losses nearly cancel. These synthetic workloads differ in both rate and source activity.

## Figure S2. All 24 original packet-delivery comparisons

Mean acquired-minus-withheld effects over 20 paired seeds per condition with Bonferroni simultaneous 95% intervals. I denotes immediate application and D denotes deferred application. Burst denotes burst/recovery traffic. Panel scales differ. Positive values indicate higher on-time delivery with report use.
