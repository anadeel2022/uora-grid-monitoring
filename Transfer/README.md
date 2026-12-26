# Local voltage monitoring with IEEE 802.11ax uplink OFDMA

This release adds 1,104 simulation branches to the earlier paper. The independent replication unit is a synthetic profile within one feeder. The 912 main branches and 192 exploratory branches share the same 48 profiles. The second block was designed after inspecting the first. Do not use 1,104 as the statistical sample size. Two previous-seed regression outputs are included separately and do not enter any estimates. The [results and eight figures](RESULTS.md) describe the design, comparator sources and limitations. The two-feeder analysis runs independently of the earlier studies.

## Inspect without compiling ns-3

Open figures/ for the eight PDF and PNG figures. Start with analysis/policy_primary.csv (24 comparison intervals) and analysis/report_family.csv (eight selected-report intervals). In each row mean = left minus right in milliseconds. A negative duration favors the left policy. See cross/analysis/effects.csv for the controls that share a reporting split. Use metric=weighted for H. Do not count the extra rows containing other endpoints as independent hypotheses. The planned analysis is recorded in Protocol.md and cross/Design.md. PLAN.sha256 and cross/PLAN.sha256 capture the respective plans, codes and inputs. These are local records. Only the second was designed with knowledge of the first results. MANIFEST.sha256 covers the distributed files except itself.

From the repository root, run `python unpack.py --study transfer` with Python 3.12 to restore the data. For the full analysis use Linux or WSL2 with g++, python3-venv and GNU coreutils. Git, CMake 3.x and Ninja are needed for the optional ns-3 build. Use a fresh checkout in a path without spaces. From the Transfer directory, run

    python3 -m venv .venv
    source .venv/bin/activate
    python3 -m pip install -r requirements.txt
    bash verify.sh

No simulator access or internet is needed once dependencies are installed. This verifies hashes, runs independent C++ learner replays, checks packet and PHY logs, recomputes all analysis tables and redraws the figures. The tested environment was Linux x86_64, Python 3.12.16 and GCC/libstdc++ 14.2. A different standard library may implement gamma variates differently. Do not disable assertions. Generated files replace the copies inside the extracted working directory. The manifest covers the files in this directory after unpacking, before recalculation. Run the hash check before recalculating. For plot-only changes run python3 figures.py. The cross figure needs cross/analysis/effects.csv. Every panel uses labels.json or the four additional color keys in figures.py.

## Optional complete network rerun in a new checkout

Use a separate checkout and unpack the data there to preserve the original raw outputs. First activate the environment as above, then run these commands from Transfer. They download a clean copy of the public fork https://github.com/imec-idlab/WiFi_UORA_ns3 at 26a409827af27bf18e4f9bc69d16fc30c587d850. The four Python edits under code/ instrument it for the experiment. Use the default, dedicated checkout folder only. The ns-3 3.38-based build uses C++17. The simulation code and modifications are supplied under GPL-2.0, see code/COPYING.

    bash code/build_ns3.sh
    bash build_cross.sh
    main="$PWD/ns3_checkout/build/scratch/ns3.38-final-uora"
    diag="$PWD/ns3_checkout/build/scratch/ns3.38-cross-uora"
    bash regression.sh "$main"
    python3 cross/verify_anchors.py "$diag"
    mkdir replay_original
    mv raw replay_original/main_raw
    mv cross/raw replay_original/extra_raw
    python3 run.py "$main" 6
    python3 cross_run.py "$diag" 6
    bash check.sh
    bash check_cross.sh
    python3 figures.py

Compare the frozen and recreated outputs with diff -qr replay_original/main_raw raw and diff -qr replay_original/extra_raw cross/raw. The drivers skip complete existing branches, so the two move commands matter. Do not use verify.sh on an altered archive. Cross-run analysis depends on the main analysis. Running run.py without an executable recreates jobs.json and permutation inputs. Running cross_run.py without an executable recreates the second job list. Neither is needed for ordinary execution. The cross scenario adds four variants and is derived from the original with python3 cross/derive.py. The original source does not implement these additional scheduler options. Do not pass the main executable to cross_run.py. The six-slot replay requires valid learner logs.

Inputs for all jobs are supplied. To regenerate only the electrical cases, make a separate working directory, copy power.py into it and run it there with pandapower 3.5.6 and its compatible dependencies. The electrical generator uses case33bw and create_cigre_network_lv. The archived version used the network generator in a separate Python environment. Solver or package changes may affect low-order numerical digits. A simulation rerun uses the included inputs exactly.

## Interpreting the files

profiles.csv contains load class, onset, clearance, slack, affected buses, offered packets including warm-up, radio profile and seed. The seed fixes generation, phase and random run assignment for every policy within a profile. Inputs contain UDP packet IDs, bus mappings, voltage states, load factors, static weights and independent weight permutations. Actual event values are used for scoring and generation. The AP uses received timestamps and the nominal weights only.

The prefix in raw/ is feeder_index_rule_condition. Each branch has a summary, packet file including all offers, PHY time log and a short event log for the intervention window. Learners additionally have a feedback log. The six- and nine-slot validators independently recalculate scores and rewards from the reported codes and verify eligibility in the top set plus actual on-air scheduled station identities. Scores tied at the cutoff are allowed. The check excludes a terminal poll with no following grant decision. It does not establish external equivalence to another simulator implementation.

The primary rule names are grid, age, oldest and shuffled (candidate, unit weights, age only at grant, permuted weights), rr and backlog (credit and reported backlog), sa and ra5 (zero and five random slots), discovery (ascending cached code), binary, cucb, range and cts (CUCB binary, CUCB fairness, alternative normalization and Thompson fairness). The learner methods are adaptations of Agbeve et al., https://arxiv.org/abs/2611.17898, with credit data priority and a shared local workload. See cross/Design.md for grantw, pollw, mixc and mixw. We retain the fork's double debit for credit service. These settings are alternatives and ablations, not thirteen independently reproduced published systems.

A admits updates, W suppresses only the selected QoS Null updates, N skips that poll. The selected opportunity is the first feasible poll at or after 1.200 s. In analysis/runs.csv, weighted is H in ms, delay is the unweighted average per affected bus, maxdelay is the last affected indication, det80 is the percent by 80 ms, complete80 is 100 or 0 per profile, missed150 counts buses still hidden at event end. Stale is mean false-low indication time per affected bus in the next 80 ms, stale_depth weights by the event deficit. Fresh20, fresh40 and fresh80 are percents of all bus-ms observed within that age during the first 80 ms. RMSE is voltage error in p.u. for observed samples during that window. Missing is the missing share in percent. Delivery includes all offers in [1.100,1.480) s with an 80 ms deadline. Failed includes late and absent arrivals. Packet misses and delayed bus indications have different denominators.

Airtime uses the union of logged transmission intervals clipped to [1200,1560) ms. report_ms includes all BSRP and QoS Null transmissions. In analysis/airtime.csv, bsrp_ms counts only explicit poll triggers and immediate Null responses. basic_null_ms counts Null transmissions in response to Basic triggers. These are classified by the previous trigger and a 16 microsecond interframe gap plus propagation. exclusive_ms removes time overlapping a non-report transmission. One CIGRE binary-CUCB case had 0.124 ms of explicit-poll overlap. All are kept. No estimate of recovered capacity or energy is inferred.

analysis/effects.csv contains comparisons and sensitivity calculations. Supplemental all_pairs.csv is exploratory, with pointwise intervals and an additional 156-comparison family for H. Blank bounds for constant differences indicate no variance estimate. The deadline sweep reuses the same logs and leaves the 80 ms MAC configuration unchanged. sensitivity_alignment.csv includes zero deficit buses. Pairing checks refer only to the selected exchange. Input checks for omission do not require identical post-decision radio activity. The seed, never the individual packet or bus, is the replication unit.
