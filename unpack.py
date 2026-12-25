"""Restore archived simulation records on Python 3.12+. Never overwrite a run."""
from pathlib import Path
import hashlib
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parent

def restore():
    for line in (ROOT / "datasets/SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        archive = ROOT / name
        study = archive.name.removesuffix(".tar.xz")
        folders = ["results"] if study == "UORA_final_protocol_validation" else ["raw", "inputs"]
        targets = [ROOT / study / f for f in folders]
        if all(t.is_dir() for t in targets):
            continue
        if any(t.exists() for t in targets):
            raise FileExistsError(f"Partial study in {study}. Use a fresh checkout to recover the archived runs.")
        if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Checksum mismatch in {name}")
        print(f"Restoring {study}", flush=True)
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            with tarfile.open(archive, "r:xz") as tar:
                tar.extractall(tmp, filter="data")
            for target in targets:
                (Path(tmp) / study / target.name).rename(target)

if __name__ == "__main__":
    restore()
