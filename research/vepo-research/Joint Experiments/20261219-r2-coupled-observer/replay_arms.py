"""Replay the observer with labels bound to the archived build receipts."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ARMS = ("control", "algebra", "computation", "joined")
PIN_SHA = "b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6"
PIN_REV = "2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binaries", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    archived = here.parent / "20261219-r1-matrix/evidence/builds.json"
    record = json.loads(archived.read_text())
    out = args.output.resolve()
    out.mkdir()
    receipt = {"build_receipt_sha256": hashlib.sha256(archived.read_bytes()).hexdigest(),
               "fixture_sha256": hashlib.sha256((here / "observer.py").read_bytes()).hexdigest(),
               "arms": {}}
    pin = shutil.which("vepo")
    if pin is None:
        raise SystemExit("vepo is missing from PATH")
    cases = [("pin", Path(pin), PIN_SHA, PIN_REV)] + [
        (arm, args.binaries.resolve() / (arm + ".vepo"),
         record["arms"][arm]["sha256"], record["arms"][arm]["revision"])
        for arm in ARMS
    ]
    reference = None
    for arm, binary, sha, rev in cases:
        raw = out / (arm + ".raw.json")
        summary = out / (arm + ".json")
        with summary.open("xb") as stream:
            subprocess.run([sys.executable, "-B", here / "observer.py", binary,
                            "--raw", raw, "--arm", arm, "--expected-binary-sha", sha,
                            "--source-revision", rev], cwd=here, stdout=stream,
                           check=True, timeout=120)
        result = json.loads(raw.read_text())
        assert (result["arm"], result["binary_sha256"], result["source_revision"]) == (arm, sha, rev)
        stable = summary.read_bytes()
        if reference is None:
            reference = stable
        assert stable == reference, arm
        receipt["arms"][arm] = {
            "binary_sha256": sha, "binary_version": result["binary_version"], "source_revision": rev,
            "raw_sha256": hashlib.sha256(raw.read_bytes()).hexdigest(),
            "summary_sha256": hashlib.sha256(stable).hexdigest(),
        }
        print(arm, sha, "matched", flush=True)
    (out / "receipt.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
