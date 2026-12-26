"""Restore checked archive groups into an existing checkout (Python 3.12+)."""
import argparse
import hashlib
from pathlib import Path
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parent
STUDIES = ("all", "original", "extension", "transfer")
# Each archive owns whole directories. No extracted directory is overwritten.
ARCHIVES = {
    "UORA_final_protocol_validation": ("original", "UORA_final_protocol_validation", ("results",)),
    "UORA_IJEPES_Revision_V2": ("original", "UORA_IJEPES_Revision_V2", ("raw", "inputs")),
    "IJEPES_Matched_Benchmark": ("original", "IJEPES_Matched_Benchmark", ("raw", "inputs")),
    "Extension": ("extension", "Extension", ("inputs", "raw")),
    "Extension-replication": ("extension", "Extension", ("replication", "regression", "reference/raw")),
    "Transfer": ("transfer", "Transfer", ("raw",)),
    "Transfer-controls": ("transfer", "Transfer", ("inputs", "cross/raw")),
}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def unpack_one(archive, expected, targets):
    if digest(archive) != expected:
        raise ValueError(f"Checksum mismatch in {archive.name}. Restore the original archive.")
    if all(p.is_dir() for p in targets):
        return
    if any(p.exists() for p in targets):
        raise FileExistsError(f"Partial extraction of {archive.name}. Use a fresh checkout.")
    print(f"Restoring {archive.name}", flush=True)
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        with tarfile.open(archive, "r:xz") as source:
            source.extractall(tmp, filter="data")
        sources = [Path(tmp) / p.relative_to(ROOT) for p in targets]
        if not all(p.is_dir() for p in sources):
            raise ValueError(f"Incomplete data in {archive.name}")
        for src, target in zip(sources, targets):
            target.parent.mkdir(parents=True, exist_ok=True)
            src.rename(target)


def restore(study="all"):
    if study not in STUDIES:
        raise ValueError(study)
    hashes = {}
    for line in (ROOT / "datasets/SHA256SUMS").read_text(encoding="utf-8").splitlines():
        expected, name = line.split()
        if name in hashes:
            raise ValueError(f"Duplicate archive entry {name}")
        hashes[name] = expected
    for stem, (group, folder, paths) in ARCHIVES.items():
        if study in ("all", group):
            name = f"datasets/{stem}.tar.xz"
            unpack_one(ROOT / name, hashes[name], [ROOT / folder / p for p in paths])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", choices=STUDIES, default="all")
    restore(parser.parse_args().study)
