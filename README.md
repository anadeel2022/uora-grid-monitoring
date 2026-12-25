# Queue information and voltage monitoring over IEEE 802.11ax

Reproduction materials for *Report Timing and Queue-Information Benefits in UORA-Assisted Uplink OFDMA Networks*. The experiment asks whether applying decoded buffer reports helps a gateway receive timely packets and track feeder voltage changes.

[Review the ten figures](Final/IJEPES_Figure_Review_Final.pdf) · [Monitoring results](UORA_IJEPES_Revision_V2/RESULTS.md) · [Matched comparisons](IJEPES_Matched_Benchmark/RESULTS.md)

![Gateway voltage tracking after two disturbances](Final/Fig_4.png)

## Run from a checkout

The first run verifies and extracts the three compressed data archives automatically. Allow 400 MB of free space. To use the individual study scripts directly, run `python unpack.py` from the repository root first. Existing study directories with extracted data are preserved. Use a fresh checkout for an independent replay.

Use Python 3.12. The root requirements cover the archived analysis and figure workflow. In Windows PowerShell run these commands from the repository root.

```powershell
py -3.12 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe reproduce.py verify
& .\.venv\Scripts\python.exe reproduce.py figures
```

On Linux or Ubuntu under WSL2 use a fresh checkout for the full analysis. This rebuilds derived tables and figures in place and checks the archived runs. It requires Bash and GNU coreutils. It leaves the raw simulation files unchanged.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python reproduce.py full
```

The quick check verifies arm coverage, shared raw records and airtime accounting. The figures command adds rendering from saved tables. The full command reruns the original controls, statistical analyses, monitoring and benchmark audits, and extraction from packet and PHY records. PDF metadata and typography can vary by environment. Compare numerical tables for reproducibility.

## Study design

| Directory | Contents | Recorded branches |
|---|---|---:|
| [Original study](UORA_final_protocol_validation/README.md) | 60 stations, two traffic families, two response rules, two timing conditions | 480 |
| [Feeder monitoring](UORA_IJEPES_Revision_V2/README.md) | 33-bus feeder, core and sensitivity scenarios | 480 |
| [Matched benchmark](IJEPES_Matched_Benchmark/README.md) | Five configurations on matched traces, immediate application | 300 including 120 reused |
| [Final figures](Final/README.md) | Vector PDFs, PNGs, numerical inputs, captions and LaTeX commands | |

The three archives contain 1,140 distinct experiment branches after counting the 120 shared branches once. Branches are paired within seeds. Treating every branch as an independent observation would overstate precision.

A uses decoded updates from the selected exchange. W withholds those updates while preserving the exchange. N omits that exchange. A versus W isolates report use within the specified observer and scheduling conventions. A versus N also changes service opportunities. The feeder drives telemetry in one direction. Voltage tracking describes the gateway's measurement error. There is no closed-loop power-system control. The buffer-aware rule is a single-category adaptation.

## Rebuild the simulator

Follow the linked study instructions separately in disposable copies. Each study provides its own scenario, source instrumentation, build script and inputs. Keep each simulator checkout separate. The scripts use [WiFi_UORA_ns3](https://github.com/imec-idlab/WiFi_UORA_ns3) at commit `26a409827af27bf18e4f9bc69d16fc30c587d850`. Use the study-specific environments for feeder generation and compilation. Keep the original outputs for comparison and use empty output directories for fresh simulations because the runners can skip completed records.

The ns-3 modifications carry GPL-2.0 terms. See [COPYING](COPYING) and the individual source notices. The upstream simulator is fetched during build. No license change is intended for third-party material.
