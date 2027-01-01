"""Run bounded compatibility fixtures with two supplied builds from the same Git base."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import re
import subprocess
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--pin", type=Path, required=True)
parser.add_argument("--candidate", type=Path, required=True)
parser.add_argument("--rg", type=Path, required=True, help="real ripgrep executable")
args = parser.parse_args()
pin, candidate, rg = (p.resolve(strict=True) for p in (args.pin, args.candidate, args.rg))
if pin == candidate or rg in {pin, candidate}:
    parser.error("provide separate pin, candidate, and real rg executables")
cases = Path(__file__).resolve().parent / "cases"
identity = {}
for side, binary in [("pin", pin), ("candidate", candidate)]:
    result = subprocess.run([binary, "--version"], text=True, capture_output=True,
                            timeout=10, check=True)
    version = result.stdout.strip()
    if not re.search(r"\(2bb27f6, (?:clean|dirty)\)$", version):
        parser.error(f"{side} must report the expected build base 2bb27f6, got {version!r}")
    if side == "pin" and not version.endswith("(2bb27f6, clean)"):
        parser.error("the baseline must be a clean build")
    identity[side] = {"reported_version": version,
                      "sha256": hashlib.sha256(binary.read_bytes()).hexdigest()}
if identity["pin"]["sha256"] == identity["candidate"]["sha256"]:
    parser.error("pin and candidate contain identical executable bytes")
result = subprocess.run([rg, "--version"], text=True, capture_output=True, timeout=10, check=True)
if not result.stdout.startswith("ripgrep "):
    parser.error("--rg did not report ripgrep")
suite = [
    ("rg_bypass", "rg_shim.py", [rg], [rg]),
    ("namespaced_orphan", "orphan.py", ["0", "team/work"], ["1", "team/work"]),
    ("late_checkpoint", "timeout.py", ["0", "0"], ["1", "1"]),
]
results = []
for case, script, control, intervention in suite:
    for side, binary, options in [("pin", pin, control), ("candidate", candidate, intervention)]:
        result = subprocess.run([sys.executable, "-B", cases / script, binary, *options],
                                text=True, capture_output=True)
        record = {"case": case, "side": side, "exit_code": result.returncode}
        if result.returncode:
            record.update(status="failed", stdout=result.stdout, stderr=result.stderr)
        else:
            try:
                output = json.loads(result.stdout)
            except json.JSONDecodeError:
                output = None
            if isinstance(output, dict):
                record.update(status="passed", result=output)
            else:
                record.update(status="failed", error="fixture did not return a JSON object",
                              stdout=result.stdout, stderr=result.stderr)
        results.append(record)
failed = sum(record["status"] == "failed" for record in results)
print(json.dumps({"platform": platform.system(), "machine": platform.machine(),
                  "identity": identity,
                  "summary": {"passed": len(results) - failed, "failed": failed},
                  "results": results}, indent=2))
raise SystemExit(int(failed != 0))
