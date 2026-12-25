"""Verify recorded runs, optionally refresh analyses, then render all figures."""
import argparse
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
    print("Verified 1,140 distinct experiment branches, including 120 shared across two archives counted once.")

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

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["verify","figures","full"], default="verify", nargs="?")
    mode = parser.parse_args().mode
    from unpack import restore
    restore()
    if mode=="full":
        refresh()
    verify()
    if mode!="verify":
        import fitz
        for script in ("model","plots","assemble"):
            run(fig,sys.executable,script+".py")
        with fitz.open(fig/"IJEPES_Figure_Review_Final.pdf") as review:
            assert len(review)==10
        print("Rendered ten figures in Final/")
