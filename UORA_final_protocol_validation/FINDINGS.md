# Final simulation findings

None of the eight conditions met the prespecified joint criterion. The final study therefore does not independently establish the proposed aggregate-masking pattern in this ns-3 instrument. This is insufficient evidence for the joint claim, not evidence that every information effect is zero or that displacement is impossible.

Under immediate use with on/off traffic, the initial-cohort A−W gains were +4.944 pp for credit RR (simultaneous 95% interval [+2.815,+7.074]) and +6.808 pp for BSR backlog ([+4.885,+8.731]). Credit RR also had a combined gain of +1.167 pp ([+0.582,+1.752]). No later-cohort loss was supported by the simultaneous intervals in any cell. These are supported components of the prespecified effect vector, not success of the failed joint criterion. Comparing significant and nonsignificant cells does not establish a timing-by-policy interaction; no interaction test was prespecified.

## Completed evidence

The locked main experiment completed 480 runs in 160 matched scenarios: two fixed schedulers, two traffic families, two report-use conventions and 20 independent seeds within each condition. Seed IDs are shared across conditions. All main runs had 60 associated and BlockAck-ready stations at t0. All A/W offered identities, initial cohorts, selected report contents, report masking and pre-information PHY/header/time fingerprints passed the recorded checks. The fixed code/input hashes are retained, with one transparently recorded preanalysis interval-accounting correction.

The instrument controls passed: a zero-prior positive control changed the first eligible Basic service opportunity; a synthetic duplicate-report placebo reproduced A packet and PHY files exactly; deferred use left the first Basic grant unchanged in the control while later decisions could differ. A saturated engineering run observed 28.8 Mb/s payload throughput over 400 ms. This finite-window observation is not an asymptotic capacity bound.

154 of 160 matched A/W scenarios had some changed subsequent grant or grant timing. 0 selected exchanges contained no decoded report. 0 main A initial seed-cohorts were empty. Every enrolled application deadline elapsed; all offered enrolled packets were classified as timely or failed, including nondelivery for any cause.

## Primary A−W effects

Effects are percentage points of timely delivery. Intervals are simultaneous 95% paired t intervals with Bonferroni correction across the 24 primary contrasts. Initial/later/combined rows below refer to fixed offered identities within each comparison. A negative later mean alone does not satisfy the joint criterion.

| Response | Traffic | Report use | Cohort | Mean (pp) | Simultaneous 95% interval (pp) | Seeds |
|---|---|---|---|---:|---:|---:|
| backlog | burst | deferred | all | +0.915 | [-0.268, +2.099] | 20 |
| backlog | burst | deferred | initial | +2.029 | [+0.491, +3.568] | 20 |
| backlog | burst | deferred | later | +0.610 | [-0.847, +2.067] | 20 |
| backlog | burst | immediate | all | +0.054 | [-1.071, +1.179] | 20 |
| backlog | burst | immediate | initial | -0.000 | [-2.034, +2.033] | 20 |
| backlog | burst | immediate | later | +0.068 | [-1.300, +1.435] | 20 |
| backlog | onoff | deferred | all | -0.488 | [-2.346, +1.370] | 20 |
| backlog | onoff | deferred | initial | +1.046 | [-0.556, +2.648] | 20 |
| backlog | onoff | deferred | later | -0.757 | [-2.926, +1.412] | 20 |
| backlog | onoff | immediate | all | +0.361 | [-0.932, +1.655] | 20 |
| backlog | onoff | immediate | initial | +6.808 | [+4.885, +8.731] | 20 |
| backlog | onoff | immediate | later | -0.785 | [-2.333, +0.762] | 20 |
| rr | burst | deferred | all | +1.050 | [-0.185, +2.285] | 20 |
| rr | burst | deferred | initial | -0.108 | [-2.044, +1.828] | 20 |
| rr | burst | deferred | later | +1.353 | [+0.013, +2.692] | 20 |
| rr | burst | immediate | all | +0.044 | [-0.207, +0.295] | 20 |
| rr | burst | immediate | initial | +0.662 | [-0.196, +1.520] | 20 |
| rr | burst | immediate | later | -0.104 | [-0.372, +0.165] | 20 |
| rr | onoff | deferred | all | -0.266 | [-1.439, +0.908] | 20 |
| rr | onoff | deferred | initial | +0.971 | [-0.547, +2.489] | 20 |
| rr | onoff | deferred | later | -0.451 | [-1.726, +0.825] | 20 |
| rr | onoff | immediate | all | +1.167 | [+0.582, +1.752] | 20 |
| rr | onoff | immediate | initial | +4.944 | [+2.815, +7.074] | 20 |
| rr | onoff | immediate | later | +0.567 | [-0.146, +1.280] | 20 |

## Joint decision by condition

| Response | Traffic | Report use | Initial gain | Later loss | Combined gain | All three |
|---|---|---|---|---|---|---|
| backlog | burst | deferred | True | False | False | False |
| backlog | burst | immediate | False | False | False | False |
| backlog | onoff | deferred | False | False | False | False |
| backlog | onoff | immediate | True | False | False | False |
| rr | burst | deferred | False | False | False | False |
| rr | burst | immediate | False | False | False | False |
| rr | onoff | deferred | False | False | False | False |
| rr | onoff | immediate | True | False | True | False |

## What to write next

Prepare a limited controlled-simulation report centered on report-use timing, the validity of the information intervention and the boundaries of the earlier custom-model finding. Remove claims that a new predictive controller achieves overhead savings while protecting cohorts. Do not present the earlier effect as established across protocol models. Stop new simulation development under this study budget.

The next writing task is to assemble the manuscript around these frozen findings, the explicit protocol mapping and the earlier scope-limited evidence. MANUSCRIPT_HANDOFF.md supplies methods/results prose and claim boundaries. No new information-value approximation, modified margin, additional seed batch or algorithm search is required to interpret this experiment. Journal selection follows the resulting manuscript scope; the rejecting journal explicitly disallows resubmission of rejected manuscripts.

The three schemes retain fixed colors throughout: A blue (#0072B2), W orange (#D55E00), N green (#009E73). Raw data, scripts, tables and both PNG/PDF figures are included. See README.md for Windows analysis commands and Linux/WSL simulation reproduction.
