"""Verify recorded runs, optionally refresh analyses, then render all figures."""
import argparse
import json
from unpack import STUDIES, digest, restore
import os
from pathlib import Path
import shutil
import subprocess
import sys

if not __debug__:
    raise RuntimeError("Run Python without -O so that validation checks are active.")
root = Path(__file__).resolve().parent
original = root / "UORA_final_protocol_validation"
monitor = root / "UORA_IJEPES_Revision_V2"
benchmark = root / "IJEPES_Matched_Benchmark"
fig = root / "Final"
extension = root / "Extension"
transfer = root / "Transfer"
os.environ["OPENBLAS_NUM_THREADS"] = "1"

def run(directory, *args):
    print(directory.name, *args, flush=True)
    subprocess.run(args, cwd=directory, check=True)

def verify():
    import pandas as pd
    import numpy as np
    b = pd.read_csv(benchmark / "analysis/runs.csv")
    v = pd.read_csv(monitor / "analysis/runs.csv")
    a = pd.read_csv(original / "analysis/airtime.csv")
    assert (len(a),len(v),len(b)) == (480,480,300)
    for data, keys in [(a, ["scheduler","family","timing","seed"]), (v, ["name"]), (b, ["name"])]:
        assert data.groupby(keys).arm.apply(lambda x: sorted(x)==list("ANW")).all()
    matched = set(zip(b.name,b.arm)) & set(zip(v.name,v.arm))
    assert len(matched)==120
    for name,arm in matched:
        for suffix in ("packets.csv","events.csv","phy.csv","summary.json"):
            path = Path("raw") / f"{name}_{arm}_{suffix}"
            assert (monitor/path).read_bytes()==(benchmark/path).read_bytes(), path
    q = pd.read_csv(fig/"data/recount.csv")
    assert q.window_ms.value_counts().to_dict()=={400:480,720:240}
    np.testing.assert_allclose(q.gross,q.overlap+q.exclusive,atol=1e-9)
    print("Verified 1,140 original experiment branches, including 120 shared across two archives counted once.")

def refresh():
    for script in ("check_controls","analyze"):
        run(original,sys.executable,f"code/{script}.py","--root",".")
    run(monitor,"bash","verify.sh")
    for script in ("analyze","audit","report","robustness"):
        run(monitor,sys.executable,script+".py")
    run(benchmark,"bash","finish.sh")
    for directory, mapping in [
        (original,dict(original_air="airtime",cohort_outcomes="cohort_outcomes",effect_summary="effect_summary")),
        (monitor,dict(core="effects",v2="runs")),
        (benchmark,dict(bench="effects",runs="runs",airtime="airtime",between_rules="between_rules",sensitivity="sensitivity"))]:
        for dest,source in mapping.items():
            shutil.copyfile(directory/"analysis"/(source+".csv"),fig/"data"/(dest+".csv"))
    run(fig,sys.executable,"mechanism.py",str(original))
    for script in ("extract","recount"):
        run(fig,sys.executable,script+".py")


def check_preserved(study, manifest):
    """Check source and original inputs, including already unpacked runs."""
    for line in (study / manifest).read_text(encoding="utf-8").splitlines():
        expected, name = line.split(maxsplit=1)
        relative = Path(name)
        # Generated outputs may have been redrawn in this checkout.
        if {"analysis", "figures", "plots"}.intersection(relative.parts):
            continue
        if digest(study / relative) != expected:
            raise ValueError(f"Changed archived file: {study.name}/{relative}")


def check_jobs(study, plan, table, count):
    import pandas as pd

    jobs = json.loads((study / plan).read_text(encoding="utf-8"))
    data = pd.read_csv(study / table)
    assert len(jobs) == len(data) == count, table
    keys = ["case", "i", "seed", "rule", "arm"]
    actual = set(data[keys].itertuples(index=False, name=None))
    assert len(actual) == count, table
    for job in jobs:
        case, i, rule, arm = Path(job["out"]).name.split("_")
        assert arm == job["arm"]
        assert job["scheduler"] == ("grid" if rule == "shuffled" else rule)
        # Replication file names enumerate 40 seeds. The table records
        # the 20 source profiles, each used twice with different seeds.
        profile_index = int(i) % 20 if plan == "replication.json" else int(i)
        actual.remove((case, profile_index, job["seed"], rule, arm))
    assert not actual, table
    return data


def verify_extension():
    import pandas as pd

    check_preserved(extension, "SHA256SUMS")
    for plan, stem, count in [("plan.json", "", 480), ("replication.json", "rep_", 320)]:
        runs = check_jobs(extension, plan, f"analysis/{stem}runs.csv", count)
        pairs = pd.read_csv(extension / f"analysis/{stem}pairs.csv")
        keys = ["case", "rule", "seed"]
        assert len(pairs) == count // 2 and pairs.matched.all()
        assert runs.groupby(keys).arm.apply(lambda a: sorted(a) == ["A", "W"]).all()
        assert set(runs.set_index(keys).index) == set(pairs.set_index(keys).index)
    print("Verified 480 sensitivity runs and 320 replication runs (400 A/W pairs).")


def verify_transfer():
    import pandas as pd
    import numpy as np

    check_preserved(transfer, "MANIFEST.sha256")
    runs = check_jobs(transfer, "jobs.json", "analysis/runs.csv", 912)
    extra = check_jobs(transfer, "cross/jobs.json", "cross/analysis/new_runs.csv", 192)
    assert runs.arm.value_counts().to_dict() == {"A": 624, "W": 192, "N": 96}
    assert extra.arm.eq("A").all()
    assert set(extra.rule) == {"grantw", "pollw", "mixc", "mixw"}
    combined = pd.concat([runs, extra], ignore_index=True)
    assert (combined.received + combined.failed == combined.offered).all()
    assert combined.weighted.between(0, 150).all()
    by_seed = combined.groupby(["case", "seed"])
    assert len(by_seed) == 48 and by_seed.size().eq(23).all()
    assert by_seed[["bytes", "offered", "event", "profile"]].nunique().eq(1).all().all()
    profiles = combined.drop_duplicates(["case", "seed"])
    cells = profiles.groupby(["case", "event", "profile"]).size()
    assert len(cells) == 8 and cells.eq(6).all()
    pairs = pd.read_csv(transfer / "analysis/pair_checks.csv")
    assert len(pairs) == 192 and pairs.matched.all() and pairs.skip_present.sum() == 96
    # Recalculate means and all interval endpoints from matched run-level observations.
    from scipy.stats import t
    values = combined.set_index(["case", "rule", "arm", "seed"]).weighted.sort_index()
    assert values.index.is_unique
    for location, family in [("analysis/policy_primary.csv", 24),
                             ("analysis/report_family.csv", 8),
                             ("cross/analysis/effects.csv", 18)]:
        effects = pd.read_csv(transfer / location)
        effects = effects[effects.metric == "weighted"]
        assert len(effects) == family
        assert not effects.duplicated(["case", "left", "right"]).any()
        for row in effects.itertuples():
            control = getattr(row, "control", "A")
            diff = values.loc[row.case, row.left, "A"] - values.loc[row.case, row.right, control]
            assert len(diff) == 24 and diff.notna().all()
            half = t.ppf(1 - 0.025 / family, 23) * diff.sem()
            mean = diff.mean()
            np.testing.assert_allclose([row.mean, row.lo, row.hi],
                                       [mean, mean - half, mean + half], rtol=1e-9, atol=1e-9)
    print("Verified 912 main and 192 exploratory runs on 48 profiles and 50 adjusted contrasts.")


def render_original():
    import fitz

    for script in ("model", "plots", "assemble"):
        run(fig, sys.executable, script + ".py")
    with fitz.open(fig / "IJEPES_Figure_Review_Final.pdf") as review:
        assert len(review) == 10
    print("Rendered ten figures in Final/")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["verify", "figures", "full"], default="verify", nargs="?")
    parser.add_argument("--study", choices=STUDIES, default="all")
    args = parser.parse_args()
    full = args.mode == "full"
    render = args.mode != "verify"
    restore(args.study)
    if args.study in ("all", "original"):
        if full:
            refresh()
        verify()
        if render:
            render_original()
    if args.study in ("all", "extension"):
        if full:
            # This script already refreshes the three graphics.
            run(extension, "bash", "verify.sh")
        verify_extension()
        if render and not full:
            run(extension, sys.executable, "plots.py")
    if args.study in ("all", "transfer"):
        if full:
            run(transfer, "bash", "check.sh")
            run(transfer, "bash", "check_cross.sh")
        verify_transfer()
        if render:
            run(transfer, sys.executable, "figures.py")
    if args.study == "all":
        print("3,044 recorded branches. Reused controls and verification replays excluded.")
