"""Read-only handoff check. Run from the Vepo repository. No hidden fixtures are read."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

home = Path(__file__).resolve().parent
original = "9b018c58ac85d9667b73e45d8ac66b045dfe7abc2df9f7f4c2658fa78180e509"
pr = "525bb7d41dd6ce97710304d7ec1aea943620d320"


def command(*args):
    p = subprocess.run(args, capture_output=True, timeout=30)
    if p.returncode:
        raise RuntimeError(f"{args[1]} failed: {p.stderr.decode(errors='replace')[:350]}")
    return p.stdout


def require(ok, message):
    if not ok:
        raise ValueError(message)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--vepo", default="vepo", help="trusted Vepo binary")
    ap.add_argument("--pin", default=original, help="full saved Delta ID to check")
    args = ap.parse_args()
    binary = shutil.which(args.vepo)
    require(binary, "No Vepo executable found")
    print("CLI", binary, command(binary, "--version").decode().strip(), flush=True)
    print("SHA256", hashlib.sha256(Path(binary).read_bytes()).hexdigest())
    print("Host capabilities below are CLI flags only. No runtime has been started.")
    for cmd, marker in [("mcp", "--integrate"), ("mcp", "--listen"), ("compute batch", "--virtual"),
                        ("compare", "--cross-test"), ("verify", "--mode"), ("experiment", "--budget"),
                        ("draft publish", "--token"), ("syntax", "--stream"), ("team", "watch")]:
        p = subprocess.run([binary, *cmd.split(), "--help"], capture_output=True, timeout=15)
        print(cmd, marker, "present" if p.returncode == 0 and marker.encode() in p.stdout else "unavailable")
    print("Current Git HEAD", command("git", "rev-parse", "HEAD").decode().strip())
    print("Published PR snapshot", pr, "(check live refs separately)")
    require(len(args.pin) == 64 and all(c in '0123456789abcdef' for c in args.pin), "Expected a full Delta ID")
    frozen = home / "Paused wave 11"
    files = {}
    for line in (frozen / "protocol.sha").read_text().splitlines():
        digest, rel = line.split(None, 1)
        require(rel in {"SPEC", "BRIEF", "DESIGN", "PLAN.md"} or
                (Path(rel).parent == Path("base") and rel.endswith(".py")), "Unknown protocol path")
        raw = (frozen / rel).read_bytes()
        require(hashlib.sha256(raw).hexdigest() == digest, f"Frozen file changed: {rel}")
        if rel.startswith("base/"):
            files["research/portfolio/" + Path(rel).name] = raw
    require(len(files) == 10, "Incomplete frozen package")
    paths = command(binary, "ls", args.pin, "research/portfolio").decode().splitlines()
    require(set(p for p in paths if p.endswith(".py")) == set(files), "Portfolio Python path set changed")
    for path, source in files.items():
        row = json.loads(command(binary, "read", args.pin, path, "--json"))
        require(row["delta_id"] == args.pin and row["path"] == path and row["executable"] is False
                and row["content"].encode() == source, f"Pinned bytes or mode mismatch: {path}")
    report = json.loads(command(binary, "syntax", "--json", "--delta", args.pin, *files))
    row, = report["results"]
    require(row["delta_id"] == args.pin and row["status"] == "clean" and row.get("draft") is None
            and [f["path"] for f in row["files"]] == list(files)
            and all(f["issue"] is None and not f["executable"] for f in row["files"]), "Syntax receipt mismatch")
    print("MATCH", args.pin, "10 Python files, bytes, modes, clean syntax.")
    print("This verifies the frozen module set only. No tests or hidden variants were run.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, KeyError, subprocess.TimeoutExpired) as e:
        print("Preflight incomplete:", e, file=sys.stderr)
        sys.exit(1)
