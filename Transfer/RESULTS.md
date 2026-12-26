# How quickly does the collector display a voltage excursion?

With immediate report application, voltage-weighted age yielded a mean hidden undervoltage duration of **12.16 ms** on the Baran–Wu feeder and **15.14 ms** on the CIGRÉ low-voltage network. In both networks, the adjusted comparisons favored this rule over backlog ordering and the tested learning policies. The comparisons with credit round robin, unweighted age and permuted weights leave the specific contribution of electrical weighting unresolved.

[Protocol](Protocol.md) · [Profile design](profiles.csv) · [Reproduction instructions](README.md) · [Other studies](../README.md)

## Comparing complete scheduling policies

Each entry gives the paired difference in milliseconds, voltage-weighted age minus the row policy, followed by its simultaneous 95% confidence interval. Negative differences favor voltage-weighted age. The 24 paired t intervals use a Bonferroni adjustment across both networks, with 24 matched profiles per network and 23 degrees of freedom per contrast.

| Comparator | Baran–Wu 33-bus | CIGRÉ low voltage |
|---|---:|---:|
| Credit round robin | −0.64 [−3.43, 2.14] | −1.66 [−4.78, 1.45] |
| BSR backlog | −5.87 [−9.25, −2.48] | −11.41 [−15.33, −7.49] |
| Scheduled polling only | −1.97 [−4.69, 0.76] | −1.69 [−3.86, 0.47] |
| Credit round robin, five random-access units | −1.45 [−4.20, 1.30] | −1.48 [−4.48, 1.53] |
| Buffer discovery | −0.53 [−3.39, 2.33] | −1.06 [−4.59, 2.47] |
| CUCB, binary reward | −65.12 [−84.61, −45.63] | −60.24 [−75.36, −45.11] |
| CUCB, fairness reward | −3.15 [−5.85, −0.45] | −6.64 [−10.51, −2.78] |
| CUCB, full-range normalization | −2.99 [−5.65, −0.34] | −6.32 [−10.20, −2.44] |
| Thompson sampling, fairness reward | −19.39 [−28.49, −10.28] | −25.06 [−30.27, −19.85] |
| Age at data grant only | −1.88 [−5.03, 1.28] | −1.29 [−3.85, 1.26] |
| Unweighted age at both stages | −1.42 [−3.59, 0.76] | −0.37 [−3.59, 2.85] |
| Permuted electrical weights | −1.72 [−3.60, 0.16] | −2.22 [−4.85, 0.41] |

[Full-precision intervals and sensitivity analyses](analysis/policy_primary.csv) · [Arm means](analysis/means.csv) · [Individual runs](analysis/runs.csv)

![Paired contrasts for hidden undervoltage on each feeder](figures/Fig03_Paired_contrasts.png)

**Coverage depends on the deadline.** At 40 ms on the CIGRÉ network, the collector displayed every affected bus in 21 of 24 profiles under voltage-weighted age and 24 of 24 under unweighted age. Both reached 24 of 24 by 80 ms. A shorter mean weighted duration can therefore coincide with fewer profiles meeting a strict all-bus deadline. This [descriptive sweep](analysis/deadline_sweep.csv) rescores the same records with the MAC deadline fixed at 80 ms.

## Using a single report

A applies the decoded queue reports at the selected opportunity. W retains that exchange but withholds the selected queue updates. N omits the exchange. The first feasible poll at or after 1.200 s is the only intervention. A minus W measures report use under a fixed rule. A minus N also changes the transmission opportunities.

For voltage-weighted age, the A minus W differences were −0.19 ms [−0.59, 0.21] and −0.29 ms [−1.06, 0.49] on Baran–Wu and CIGRÉ, respectively. Among the [eight adjusted report-use comparisons](analysis/report_family.csv), only unweighted age on Baran–Wu excluded zero, at −2.94 ms [−4.99, −0.89]. The policy differences above cannot be attributed to that single report. Figure 8 also presents [pointwise omission comparisons](analysis/effects.csv).

## Exploratory polling and grant controls

The main learning rules use nine scheduled polls. Voltage-weighted age uses six scheduled and three random-access reporting units. To examine that difference, the [follow-up design](cross/Design.md) holds the six-plus-three split fixed and varies polling order and data-grant priority separately. It adds 192 branches on the same 48 profiles after the main results were inspected.

With voltage-weighted grants held fixed, changing from the adapted fairness CUCB polling order to voltage-weighted polling reduced mean hidden duration by 4.07 ms on Baran–Wu and 7.51 ms on CIGRÉ. The signed differences were −4.07 [−7.60, −0.55] and −7.51 [−12.20, −2.83] ms, respectively. The [18 exploratory contrasts](cross/analysis/effects.csv) use a separate Bonferroni adjustment. These runs reuse the original profiles and provide no independent replication.

## Figure index

| Figure | PNG and vector PDF | Supporting data |
|---|---|---|
| 1. Hidden duration across policies | [PNG](figures/Fig01_Hidden_duration.png) · [PDF](figures/Fig01_Hidden_duration.pdf) | [Runs](analysis/runs.csv) |
| 2. Nominal sensitivity and actual deficit | [PNG](figures/Fig02_Sensitivity_and_actual_deficit.png) · [PDF](figures/Fig02_Sensitivity_and_actual_deficit.pdf) | [Profiles](profiles.csv) · [Alignment](analysis/sensitivity_alignment.csv) |
| 3. Paired policy differences | [PNG](figures/Fig03_Paired_contrasts.png) · [PDF](figures/Fig03_Paired_contrasts.pdf) | [Adjusted intervals](analysis/policy_primary.csv) |
| 4. Polling order and grant controls | [PNG](figures/Fig04_Poll_and_grant_controls.png) · [PDF](figures/Fig04_Poll_and_grant_controls.pdf) | [Exploratory comparisons](cross/analysis/effects.csv) |
| 5. All-bus detection by deadline | [PNG](figures/Fig05_All_bus_deadlines.png) · [PDF](figures/Fig05_All_bus_deadlines.pdf) | [Coverage counts](analysis/deadline_sweep.csv) |
| 6. Onset and recovery | [PNG](figures/Fig06_Onset_recovery.png) · [PDF](figures/Fig06_Onset_recovery.pdf) | [Time series](analysis/curves.csv) |
| 7. Freshness, delivery, stale alarms and polling time | [PNG](figures/Fig07_Operating_tradeoffs.png) · [PDF](figures/Fig07_Operating_tradeoffs.pdf) | [Operating metrics](analysis/operating.csv) · [Airtime](analysis/airtime.csv) |
| 8. Report use and exchange omission | [PNG](figures/Fig08_Report_use.png) · [PDF](figures/Fig08_Report_use.pdf) | [Report use](analysis/report_family.csv) · [All effects](analysis/effects.csv) |

## Methods and sources

On each network, six profiles in each of four combinations cross a source-voltage drop or increased demand with uniform or heterogeneous radio and payload settings. Within a profile the policies share offered traffic, event and seed assignments. Different schedules can change subsequent channel draws. The 912 main branches comprise 13 applied policies, four withheld-report conditions and two omitted-exchange conditions per profile.

During the 150 ms synthetic event, a bus below 0.95 p.u. is hidden whenever the collector lacks a reading or displays a value at or above 0.95 p.u. At each millisecond the evaluator checks the displayed state. It averages the resulting hidden durations over affected buses with weights proportional to the actual voltage deficit below 0.95 p.u. See [measurement code](measure.py) and [electrical inputs generator](power.py).

The scheduler has no access to that realized deficit. It multiplies the age of the newest delivered timestamp by a fixed bus weight between one and two, computed from the voltage drop under a separate 5% nominal load increase. It prioritizes empty or unknown cached queues for discovery, then ranks by weighted age. It also uses weighted age for eligible data grants. The two power-flow states drive synthetic telemetry in a single wireless cell. The study evaluates collector visibility and does not establish protection performance, closed-loop stability or field reliability.

The [scheduled and random-access allocations](https://doi.org/10.23919/WMNC67099.2025.11299280) and [polling algorithms](https://arxiv.org/abs/2611.17898) motivate the comparison rules. The latter source is a preprint. We adapt the rules to a shared single-category workload, simulator and credit-service implementation. The results describe these implementations. The [protocol](Protocol.md) records rewards and normalization choices. The [nine-slot replay](check_bandits.cc) and [six-slot checks](check_cross.sh) check learner decisions against logged feedback.

To regenerate these figures from the repository root after installing the [dependencies](../requirements.txt), run `python reproduce.py figures --study transfer`. Use `python reproduce.py full --study transfer` under Linux or WSL2 to recalculate the tables and replay the learning decisions first.
