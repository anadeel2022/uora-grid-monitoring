# Queue information and voltage monitoring over IEEE 802.11ax

Reproduction materials for *Report Timing and Queue-Information Benefits in UORA-Assisted Uplink OFDMA Networks*. The experiments ask two questions. When does using a decoded queue report improve timely delivery? How does a polling and scheduling rule affect the time a local collector takes to display a voltage excursion?

[Two-feeder results and eight figures](Transfer/RESULTS.md) · [Monitoring replication](Extension/README.md) · [Earlier figure set](Final/README.md) · [Original packet study](UORA_final_protocol_validation/README.md)

![Time during which a low voltage remains hidden on two distribution networks, across 13 scheduling configurations](Transfer/figures/Fig01_Hidden_duration.png)

The two-feeder comparison measures the time a low voltage remains hidden, weighted by the size of the actual voltage deficit. The voltage-weighted rule reduced this time relative to backlog ordering and the tested learning policies. The adjusted comparisons with credit round robin and unweighted age were inconclusive. [Read the paired intervals and the coverage trade-off](Transfer/RESULTS.md).

## Reproduce the results

Run commands from the repository root with Python 3.12. Allow at least 1 GB for the extracted research files, plus space for the Python environment. The first invocation checks the required archives under `datasets/` and restores their contents. No ns-3 build is needed for analysis of the logged runs.

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe reproduce.py verify
& .\.venv\Scripts\python.exe reproduce.py figures --study transfer
```

### Linux or Ubuntu under WSL2

Full analysis requires Bash, GNU coreutils and a C++17 compiler (`g++`). Use a fresh checkout. The C++ checks replay the learning rules with the recorded feedback. GCC 14.2 and libstdc++ were used for the archived results.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python reproduce.py full
```

| Command | What it does |
|---|---|
| `python reproduce.py verify` | Checks archive integrity, branch coverage, shared reference runs, pairing and adjusted intervals. |
| `python reproduce.py figures` | Verifies the records and renders all figure sets from saved tables. |
| `python reproduce.py full` | Recomputes tables from the data, runs the study audits and redraws the figures. |
| `python unpack.py` | Restores data for running the individual study scripts directly. |

Add `--study original`, `--study extension` or `--study transfer` to any command to work with just one group. The default is `--study all`. For example, `python reproduce.py full --study transfer` reruns the two-feeder analysis, including the exploratory controls. The scripts leave existing raw data in place. If an extraction is incomplete, start from a fresh checkout. Analysis and plotting replace derived files in the working copy. Figure metadata and typography can vary across platforms.

## Study index

| Study | Design | Additional runs counted |
|---|---|---:|
| [Packet delivery](UORA_final_protocol_validation/README.md) | 60 stations, two traffic families, two scheduling rules and two report timings | 480 |
| [Feeder monitoring](UORA_IJEPES_Revision_V2/README.md) | 33-bus monitoring and controls | 480 |
| [Matched benchmark](IJEPES_Matched_Benchmark/RESULTS.md) | 300 comparisons including 120 shared runs | 180 |
| [Sensitivity](Extension/PLAN.md) | Radius, payload, heterogeneous links and credit accounting | 480 |
| [Replication](Extension/REPLICATION.md) | 40 paired seeds per condition on 20 reused electrical profiles | 320 |
| [Two-feeder comparison](Transfer/Protocol.md) | 48 profiles, 19 branches per profile on the Baran–Wu and CIGRÉ networks | 912 |
| [Polling and grant controls](Transfer/cross/Design.md) | Four additional configurations on those same 48 profiles | 192 |
| **Total** | **Each shared run counted once** | **3,044** |

The total counts simulation branches. Statistical sample sizes are the matched seeds or profiles in each analysis. Additional copies of reference data and verification replays are excluded. The 192 controls were designed after the 912-run comparison and are exploratory.

## Interpreting the comparisons

A applies selected reports, W withholds the corresponding queue-table updates while preserving the exchange, and N omits the exchange. A versus W isolates report use within a fixed policy. A versus N also changes transmission opportunities. Comparing two scheduling policies across a complete run addresses a separate question.

The power-flow cases drive measurement generation in one direction. Voltage visibility describes the state displayed at the collector. The experiments do not simulate relay operation, feedback control or a field deployment. The learning rules are adaptations evaluated under common simulator conventions. See [methods and sources](Transfer/RESULTS.md#methods-and-sources).

## Rebuild ns-3

For a new network simulation, run `python unpack.py` first. Follow the build instructions for the chosen study in a disposable checkout. This repository contains scenario sources, instrumentation, plans and traces. Each study uses its own checkout of [WiFi_UORA_ns3](https://github.com/imec-idlab/WiFi_UORA_ns3/tree/26a409827af27bf18e4f9bc69d16fc30c587d850) at commit `26a409827af27bf18e4f9bc69d16fc30c587d850`. The simulator drivers can skip completed runs. Keep the archived outputs separate when rerunning them.

The ns-3 modifications carry GPL-2.0 terms. See [COPYING](COPYING) and the individual source notices. Third-party materials retain their original terms.
