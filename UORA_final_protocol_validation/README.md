# Final UORA protocol-validation study

This package contains the final bounded ns-3 mechanism experiment, its source modifications, fixed inputs, raw packet/PHY outcomes, intervention checks, analysis, figures and a manuscript evidence note. Start with FINDINGS.md when results have been analyzed. PREOUTCOME_PROTOCOL.md and main_plan.json record the protocol and frozen inferential inputs. Earlier controllers and the closed cohort-constrained candidate are unchanged.

## Interpret the version correctly

This is a new protocol-level bridge using a pinned public UORA implementation, not another version of the old custom Python simulator. The two fixed responses are credit RR and AP-BSR backlog ordering. It is not a performance evaluation of the earlier No-Backlog controller. A/W masks one reporting EXCHANGE, which may contain several decoded station reports. The N arm removes that exchange and has a compound effect on information, timing and future airtime.

## Inspect or replot existing results on Windows

From the extracted project folder, create a Python environment if one is not already available. The interpreter path must be relative to the folder where that environment was created. These commands do not run ns-3 or alter raw results.

```powershell
py -3.12 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r .\requirements.txt
& .\.venv\Scripts\python.exe .\code\analyze.py --root .
& .\.venv\Scripts\python.exe .\code\plot_results.py --root .
```

Use only the final root folder containing requirements.txt and main_plan.json. Do not add a second nested project folder to the script path. If using an environment from a parent folder, supply its actual path. Scheme colors are fixed by arm in scheme_colors.json and plot_results.py; scheduler names appear in panel titles and never change an arm's color.

## Rebuild and rerun ns-3

The executed environment was Linux with g++ 13.3, CMake 4.4.4 and Python 3.12.14; runtime.json records the analysis dependencies. The C++ source needs C++17. Use Linux, or a Linux environment under WSL on Windows, for the following Bash commands. Native PowerShell commands above are for analysis only. Git, a compiler, make, CMake and Python must already be available. Build only the specified scratch target; the upstream validation example has an additional progress-bar dependency and is not needed for this experiment.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
bash code/build_ns3.sh /path/to/clean/ns3_checkout
python code/check_controls.py --root .
```

The package already includes all fixed arrival traces. A source rerun should use a separate output directory so the delivered raw evidence remains intact. Copy the project folder first, remove only the copied results/main scheduler folders (retain results/main/traces), and run:

```bash
python code/run_grid.py --binary /path/to/ns3_checkout/build/scratch/ns3.38-final-uora --root . --jobs 6
python code/analyze.py --root .
python code/plot_results.py --root .
```

run_grid.py resumes completed branches. A true rerun requires removing the copied branch outputs and completion files, not merely rerunning the command. To reproduce the controls in the copied folder, remove its feasibility completion files and use run_grid.py with --feasibility, then check_controls.py. make_traces.py records the generation process; supplied trace hashes in main_plan.json identify the exact inputs used. Do not regenerate different inputs and call them the locked experiment. No executable binary is distributed; build from the pinned upstream source and included modifications.

## Statistical and interpretation limits

There are 20 independent seeds within each condition, shared across conditions. The primary effect is a paired seed-level A−W timely-delivery difference. The joint criterion requires initial gain, later loss and combined gain in one cell with simultaneous uncertainty across 24 primary contrasts. Early/late details and N comparisons are descriptive. Packets are not independent statistical replicates. Failure is defined by an elapsed application deadline and includes all non-delivery causes. The outputs do not distinguish every MAC failure mechanism.

Identical arrival traces and common initialization do not provide event-indexed PHY/MAC randomness after policies diverge. This is paired replication under a stateful simulator. Measured reporting airtime sums concurrent transmitter durations; channel transmission occupancy is an interval union and excludes idle contention, SIFS and other silent reservations. Neither metric is a complete standardized overhead decomposition. The existing candidate was not adopted and no new delivery constraint is certified here.
