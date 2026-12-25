# IJEPES-D-26-05787 | Matched comparator extension

Read RESULTS.md and the two figures first. The final package contains raw data for 300 immediate-application branches. It reuses 120 V2 core branches (two rules × 20 seeds × three arms) and adds 180 branches (three rules × 20 seeds × three arms). No new independent replication of V2 is implied. previous/ contains historical aggregate and seed tables including the prior deferred evaluation. No V1 pilot data enter the benchmark.

## Literature implementation map

1. D. D. Agbeve et al., Evaluating UORA-Based Polling Mechanism for Latency-Sensitive Uplink Traffic in Wi-Fi Networks, WMNC 2025, [DOI](https://doi.org/10.23919/WMNC67099.2025.11299280), [author manuscript](https://arxiv.org/abs/2510.04731), Sections IV–V. The paper compares scheduled-only and UORA allocations for buffer reporting while data grants remain scheduled. We implement this contrast with the pinned fork's credit order, 0 RA (sa), 3 RA (rr, V2) and 5 RA (ra5) out of nine 26-tone RUs. The five-RA case represents an allocation evaluated in the study. The paper's traffic, PHY parameters and recommendations are not transferred as performance predictions.
2. D. D. Agbeve, F. Van Herck, A. Belogaev and J. Famaey, Evaluating Polling Schemes for OFDMA Uplink Scheduling in Time-Sensitive Wi-Fi Networks, [preprint](https://arxiv.org/abs/2611.17898), Section IV, November 2026. The discovery variant uses ascending cached queue code, unknown mapped to zero, for BSRP station selection. Stable ties use the existing credit order. We restore the prior order before Basic scheduling. Only one positive traffic category exists (TID 6, voice), so category priority has no opportunity to differentiate stations. This implements the discovery component within the original 3-RA setting. It is a single-category adaptation. No claim is made about reproducing multi-class IIoT, learning algorithms or the published numerical results.

V2 backlog orders eligible Basic grants by descending reported queue code. Its shared list can also affect subsequent polls. This differs from discovery, which targets low or unknown queues at polling time. All five variants share the same scheduling engine. Neither the comparison methodology nor the two original response rules constitute a newly optimized scheduler.

## Matched workload and endpoints

Twenty identical V2 feeder traces per rule, seeds 2810001–2810020, ten PV reductions first and ten load increases first. The first 150 ms disturbance begins within ±10 ms of 1200 ms. An opposite disturbance follows at 1550 ms. One selected BSRP at or after 1200 ms. Only the selected exchange is modified. A applies its decoded updates, W suppresses them without skipping the physical exchange, N skips it. A–W measures information use within a rule. A–N includes service timing. Between-rule A differences include all polling and service changes. Identical offered inputs and stream assignments do not imply identical realized random draws after schedules diverge.

The primary comparison uses the fraction of 32 × 80 bus-millisecond observations with a received sample at most 40 ms old during the first 80 ms from actual onset, including any observations before the selected report. An unseen bus fails freshness. There are 20 paired seed-level observations per contrast. Six between-rule comparisons and three new within-rule A–W comparisons have separate Bonferroni 95% families. Existing V2 intervals retain their four-comparison adjustment. No joint nine- or thirteen-contrast coverage is asserted. All other intervals are exploratory pointwise estimates. sensitivity.py enumerates two-sided sign flips of paired differences under a symmetry assumption, with a separate correction per A–W family.

Other measures include first-window voltage RMSE in thousandths of a per-unit voltage, measurement age in ms, and detection of true voltage below 0.95 p.u. within 80 ms. The 40 ms limit is two reporting periods, not a standards requirement. Combined delivery pools unexpired outstanding packets at 1200 ms and new arrivals in [1200,1840) ms. Reporting airtime is the union of BSRP and QoS Null transmissions from 1200 to 1920 ms. It excludes acknowledgments and spacing. Each column therefore has its own window. Electrical traces use one-way coupling with perfect local sampling and no feedback. Interpretation is limited to this local 32-station high-SNR WLAN. No claims of robustness across all V2 stress conditions are made for new rules.

## Reproduction
Use an extracted copy under Ubuntu or WSL2 with Python 3.12, Git, g++, build-essential and venv. From PowerShell start wsl and change to the extracted directory in the Linux filesystem. The archived inputs suffice to reproduce all comparisons. Use Bash commands

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    bash finish.sh
    python sensitivity.py

For full simulation in a separate copy, use

    bash code/build_ns3.sh
    exe="$PWD/ns3_checkout/build/scratch/ns3.38-final-uora"
    bash regression.sh "$exe"
    mv raw original_raw
    python run.py "$exe" plan.csv 8
    bash finish.sh
    python sensitivity.py

The runner skips completed summaries. Never reuse a raw directory for a changed design. To generate only new arms run with new.csv while keeping V2 raw files in place. The build clones imec-idlab/WiFi_UORA_ns3 commit 26a409827af27bf18e4f9bc69d16fc30c587d850, applies instrument.py and enhance.py, then compiles the scenario. The executed build reused that source tree and compiled the changed scheduler and scenario. Do not apply instrument.patch separately. The Linux scenario uses setenv/unsetenv to select discovery. License in code/COPYING. Feeder and design generators are supplied for provenance. Run only in a separate directory as they create the broader V2 design, not the comparator plan. The original feeder used pandapower 3.5.6. Archived analysis used NumPy 2.3.5, SciPy 1.17.0 and pandas 2.2.3.

analysis/acquired.csv contains policy means. between_rules.csv differences are left minus right. effects.csv is within-policy, and paired.csv holds all seed-level differences. Positive changes favor the first arm for availability and delivery, negative ones for error, age and reporting airtime. The primary flag in effects.csv denotes the first-window 40 ms A-W endpoint under each family's own correction. Raw data, checksums, audit, regression output and scripts are supplied. The two policies originally evaluated in V2 are reused, and each comparator is an independent implementation in a shared simulator. The study is a comparison with selected literature methods, not an exhaustive ranking of the field.

## Airtime audit

The stored report_ms field reproduces the original gross union. It includes QoS Null frames sent in response to Basic triggers, which can occupy exactly the same interval as data on other RUs. accounting.py calculates the exclusive duration as total transmission union minus non-report transmission union, and checks the gross union against every acquired run. Trigger attribution uses the most recent AP trigger type. The overlap calculation itself needs no trigger attribution. Exclusive duration is a descriptive secondary audit added after observing gross airtime, not an estimate of counterfactual capacity savings. analysis/airtime.csv retains all definitions in milliseconds. Run python export.py after finish.sh for the portable report. The narrative in takeaways.txt describes the archived experiment only.
