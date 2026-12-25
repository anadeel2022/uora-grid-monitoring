# IJEPES-D-26-05787 | V2 replication package

Start with RESULTS.md, then PROTOCOL.md and analysis/effects.csv. No rerun is needed to view the results. V2 is separate from the submitted 480 network experiments and the 180 V1 development runs.

## Reproduction

Use a fresh copy under Linux or Ubuntu in WSL2. In Windows PowerShell enter `wsl`, then change to the extracted directory on the Linux filesystem. Install Git, g++, build-essential, Python 3.12 and venv support. From Bash run

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    export OPENBLAS_NUM_THREADS=1
    bash verify.sh
    python analyze.py
    python audit.py
    python report.py
    python robustness.py

To reconstruct the experiments use a separate copy. Retain supplied inputs for exact replay, or run python feeder.py, python design.py , python power.py and python edge.py to regenerate the inputs and plans. Floating precision and library versions may change the final digits. Build and simulate with

    bash code/build_ns3.sh
    mv raw original_raw
    exe="$PWD/ns3_checkout/build/scratch/ns3.38-final-uora"
    python run.py "$exe" plan.csv 8
    python run.py "$exe" power.csv 2
    python run.py "$exe" edge.csv 8

Then rerun the analysis commands. Runner skips existing completed summaries. Never mix different plans in raw. The package includes all 480 raw packet tables, PHY logs, event logs and summaries. Individual station traffic, including warmup, is recorded in inputs/t*.csv. Inputs/grid*.csv are electrical references. The 96-station feasibility input t2999999_0.csv is excluded from all outcomes. Python 3.12 was used with the requirements versions for feeder generation and NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 for trace design and analysis. Use the latter versions in a separate environment if trace reproduction differs.

Upstream imec-idlab/WiFi_UORA_ns3 commit 26a409827af27bf18e4f9bc69d16fc30c587d850, instrumented ns-3.38, GPL terms in code/COPYING. The build script retrieves the same source revision used here and applies instrument.py. Do not apply instrument.patch again. The campaign used the V1 libraries compiled from the pinned tarball with Release -O1 and rebuilt the updated scenario. V2 changes the terminal time and permits a power change after initialization. The same BSR gate, 80 ms MAC lifetime and observer expiry, 2 ms AP request interval, three RA RUs and 20 MHz HE MCS 5 configuration are retained. A applies selected decoded QoS Null reports, W suppresses those updates, N skips the exchange. Deferred updates wait for a successful Basic scheduling decision. Data-carried queue reports remain available. The scheduler has no access to power-flow truth.

## Electrical and wireless model

Balanced case33bw, bus 0 slack, buses 1 through 32 monitored (pandapower indexing). Load multiplier 0.65, three unity-power-factor PV units at buses 13, 17, 31 each 0.25 MW. PV reductions to zero or 0.025 MW per unit. Load step to 0.97 or 1.05 times the base feeder load, with reactive load scaled proportionally. Five converged AC operating points form piecewise-constant synthetic traces. These are quasi-static changes, without dynamic inverters or controller feedback. The first 150 ms disturbance begins at 1200 ms plus a balanced offset. A different 150 ms disturbance begins at 1550 ms. There is no second intervention. Second-event differences reflect downstream trajectory differences. The reference time is fixed. Report selection uses the first feasible BSRP at or after it, so actual exchange time varies. The first-event outcome includes observations preceding report use.

Local cluster at 10 m radius with log-distance path loss. Power is 20 dBm until 1100 ms and then 20, 10 or 2 dBm as specified on both ends. These are link-budget changes at fixed geometry. No field calibration or feeder-wide coverage is claimed. In the core one station per bus sends padded 250-byte UDP packets with independent uniform integer phases, a 20 ms reporting period and additional 5 ms samples over 80 ms when the local voltage changes by at least 0.003 p.u. Duplicate timestamps per station are suppressed. Sampling is instantaneous and voltage is joined offline by station and generation time. Warmup packets before 1100 ms carry no measurements. Sixteen stations each convey two bus values (s+1,s+17). At 64 or 96 stations, two or three sensors per bus are used and the newest received sample is retained. This redundancy and the joint parameter changes preclude density-only claims.

Core has 20 fresh matched seeds spanning 10 PV-first and 10 load-first cases, two response rules, two report timings, three arms. Stress has 20 additional joint settings with one triplet each. Dispersed reuses the core seeds and periodic schedule, spreading supplemental samples over 145 ms per transition while preserving each station's packet count. Power reuses the same core inputs and seeds at 2 dBm. This separate exploratory comparison was added after launching the main plan to isolate transmit power from density. All auxiliary panels use immediate backlog scheduling. There are 40 distinct random run numbers across 480 branches. The original protocol manifest covers the first 360 branches. power.sha256 covers the additional 60.

## Reading the tables

analysis/runs.csv contains one row per arm and scenario. All fresh, detection, delivery and missing fields are percentages. First and second use the first 80 ms of the respective event, sampled at integer milliseconds. Full uses [1200,1840) ms. A missing sample fails freshness and is excluded from conditional age and RMSE. RMSE is in milli-per-unit. Each event is a bus whose true voltage falls below 0.95 p.u., with a successful detection requiring an observed low measurement within 80 ms of onset. Misses in the 150 ms excursion receive 150 ms in capped delay. See pre_exact.csv for detection strictly before the exchange from arrival timestamps. The 1 ms version first_pre uses gateway evaluation instants. For packet delivery initial means outstanding and unexpired at 1200 ms, later means generated in [1200,1840) ms, combined pools those packets within each seed. Application deadline is 80 ms from generation, with follow-up to 1920 ms. Reporting and total TX times are interval unions clipped to [1200,1920) ms. Reporting counts BSRP and QoS Null only, excluding interframe spacing and acknowledgments.

analysis/paired.csv contains per-seed A-W and A-N differences. effects.csv primary=True uses four Bonferroni-adjusted intervals. All other intervals and secondary_pairs.csv are exploratory pointwise 95% t intervals. Positive differences favor the first arm on availability and delivery, negative differences on age and error. Inputs use fixed balanced scenarios and independent seed blocks. Multiple buses in one event do not represent independent replications. Stress averages describe this deliberately varied panel only. checks.csv records the pre-update physical fingerprint and report matching test as a pass flag. The independent audit checks the main voltage and delivery endpoints from raw packet histories.

## Analysis audit and additional coverage check

The original 360-run protocol and the first 60-run power comparison used locked/code/final-uora.cc. verify.sh redirects the original source path to that preserved copy when verifying protocol.sha256. The final version adds an optional partialCoverage switch, disabled by default. The additional 60 exploratory edge branches use the same immediate backlog schedule and inputs, with stations 0,4,...,28 reduced to −6 dBm after initialization and all other transmitters kept at 20 dBm. A separate feasibility seed 2999999 indicated a sharp transition from high delivery at −5 dBm to near outage at −6 dBm for uniform power at this geometry. This test induces heterogeneous uplink powers. The lower-power stations still delivered data. It does not estimate outage prevalence or typical propagation. The uniform 2 dBm panel produced no observed changes in the reported acquired-arm outcomes and is retained.

The independent replay detected initial flags for packets generated at exactly 1120 ms because the simulator adds 0.08 seconds in floating-point arithmetic. The strict application deadline excludes packets expiring at 1200 ms. Analysis recomputes eligibility from recorded deadlines and verifies it against integer milliseconds in audit.py. Raw flags remain untouched. boundary_corrections counts affected records. This field is diagnostic only. Freshness and voltage outcomes never depend on the cohort flag. At locations with no observations, voltage RMSE and age condition on available samples. For incomplete coverage use missingness and unconditional freshness as primary descriptors. No communication result establishes compliance with a utility standard or validates grid control.
