# UORA and local voltage monitoring | 800-run extension

The two new simulation blocks, pairing logic, source patches, offered traffic, electrical traces and complete new branch outputs are included. This archive keeps the 480 sensitivity runs and the 320 new-seed runs separate. Their 400 A/W pairs reuse scenarios across rules. Do not count packets, buses or branches as independent experimental replicates. Earlier protocols are unchanged. No model was fitted.

From the repository root, run `python unpack.py --study extension` to restore the inputs and recorded outputs before using the instructions below. With the [root dependencies](../requirements.txt) installed on Linux or WSL2, `python reproduce.py full --study extension` restores and analyzes both blocks in one step.

## Inspect existing results

Read REPLICATION.md alongside analysis/rep_intervals.csv and analysis/rep_complete.csv. A admits the selected reports immediately. W preserves the exchange and suppresses its selected QoS Null queue-table writes. Neither extra block includes N or deferred application. The variable case has values base for uniform 250-byte publishers at 10 m, and both for mixed sizes and unequal links. The primary replication estimates have metric fresh40, adjustment 4, and low/high for a Bonferroni family across the four seed-level contrasts. prof_low/prof_high repeat the calculation over the 20 averages of the paired differences, two per profile. Each profile fixes an electrical trace and station assignment, with variations in radio random streams and routine reporting phases. These are repeated synthetic scenarios, not independent sites. The other intervals are exploratory. Each complete80 value is 100 when all affected buses were detected by 80 ms and zero otherwise. A_all and W_all are counts of such runs. A_late and W_late are bus counts. In rep_late_buses.csv the A/W columns are detection delays in milliseconds. p_exact is blank with zero discordant pairs.

For the earlier extension read PLAN.md and analysis/effects.csv. Cases onoff and burst use 20 m, onoff2 and burst2 are archived 2 m inputs. The feeder cases core, mixed, rings, joint and single denote the archived uniform baseline, mixed payloads alone, unequal links alone, both changes and one credit charge alone. A-baseA is an absolute service comparison across settings, while change is (A-W) minus the corresponding baseline (A-W) on each paired seed. All intervals in effects.csv, even for reference rows, are pointwise sensitivity summaries. Use analysis/earlier_checks.csv for the original 24 packet and four monitoring simultaneous intervals as well as the six matched rule comparisons. The new three within-comparator estimates have a separate family in comparator_checks.csv. Do not pool any of these families. Empty interval bounds denote zero empirical variance, not certainty. The traffic contrast in traffic_exploratory.csv was added during analysis to compare on/off and burst directly.

Voltage is stored in per unit (p.u.) in the new rmse_pu fields. In the previous context tables rmse_mpu means a thousandth of a p.u. A bus is fresh at a sample instant if its newest arrived measurement is at most 40 ms old. The denominator is all 32 buses for each millisecond in the first 80 ms from onset. An unseen bus fails freshness, and RMSE is conditional on available readings. Delay is time to first display below 0.95 p.u. while the 150 ms disturbance persists, capped at 150 ms. Timely detection includes exactly 80 ms. An auxiliary direct computation finds the first received post-onset measurement at each affected bus, checking the values from the display reconstruction. The columns of inputs/grid*.csv use pandapower indices 1 through 32. The bus column in analysis/*bus_delay.csv and *late_buses.csv uses conventional feeder numbers 2 through 33. Station numbers are zero based.

The original packet trace generator may list arrivals after the simulator stop. In those rows send_bytes=-999 means the scheduled send was beyond the run. The script verifies every such time. None qualifies for enrollment. The early/later cutoffs, absolute deadline and send sizes are verified independently. analysis/radius_boundary.csv reports every eligible timely status change on replay from 2 to 20 m. The 80 ms cohort deadline is separate from the monitor's age limit and detection budget.

## Recompute all summaries from the delivered CSV files

Use a copy of this directory under Linux or Windows Subsystem for Linux. The verification below needs no ns-3 build or network access once Python dependencies are available. SHA256SUMS checks the original package, so run it before regenerating files. With Python 3.12, use

    sha256sum --quiet -c SHA256SUMS
    python3 -m venv .venv
    source .venv/bin/activate
    python3 -m pip install -r requirements.txt
    bash verify.sh

The analysis was tested with Python 3.12, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 and Matplotlib 3.10.8. A different compatible release can change float print precision or PDF bytes. Do not disable Python assertions. The optional context/feeder.py needs pandapower and reconstructs electrical traces in its current working directory. Replay uses the supplied voltage values so this dependency is unnecessary for the checks. The 20 additional t28101xx inputs are inherited stress inputs and remain because they are in the initial integrity manifest.

## Rerun the simulator from source

Use a second working copy. The original run linked the changed scheduler and scenario against a cached ns-3.38 build. The clean patch sequence was checked against the edited source used in that build. The build script below uses the public WiFi_UORA_ns3 fork at 26a409827af27bf18e4f9bc69d16fc30c587d850. Install git, g++, CMake 3.25 or later in the 3.x series, Ninja, standard build tools and the Python dependencies. Use a fresh checkout directory with no local edits. File code/COPYING contains the accompanying GPL terms.

    bash code/build_ns3.sh
    (cd ns3_checkout && sha256sum --quiet -c ../reference/patched-files.sha256)
    exe="$PWD/ns3_checkout/build/scratch/ns3.38-final-uora"
    mv regression regression_snapshot
    python3 regression.py "$exe"
    mv raw raw_snapshot
    mv replication replication_snapshot
    python3 run.py "$exe" --jobs 6
    python3 replicate.py "$exe" 6
    bash verify.sh

The two launchers reuse outputs if present, hence the separate working copy and snapshot moves. Regression reruns one seed from each old workload for both schedulers under A and W. All 32 reference digests matched in the development environment. Check any compiler or architecture differences before interpreting mismatches. plan.json and replication.json are complete argument lists. PLAN.sha256 and REPLICATION.sha256 record the settings and inputs before each block. Replay reads the frozen inputs, so do not regenerate them first. context/design.py supplies the phase generation used by replicate.py. The first 480 jobs are logged in raw, the other 320 in replication. The directory reference/raw contains 240 earlier reference runs for the paired comparisons. Eight filesets in regression are verification replays, excluded from the experiment count.

## Scope of archived context

context contains selected earlier seed-level and aggregate tables for the 480 submitted runs, the 480 feeder and control branches, and the 300-run matched comparison (120 reused and 180 new). The underlying earlier full experiment packages remain separate. check_context.py verifies the estimates against those supplied tables, while reference/raw enables a second reconstruction of all raw comparators used directly in the new sensitivity tests. The archive does not include private editorial correspondence or the manuscript.
