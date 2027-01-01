#!/usr/bin/env python3
"""Append a UTC research observation or time a command without storing its output."""
import argparse, datetime as dt, fcntl, hashlib, json, os, platform, subprocess, sys, time, uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")

def git(*args):
    p = subprocess.run(["git", *args], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    return p.stdout.strip() if p.returncode == 0 else None

def append(row):
    with (ROOT / "events.jsonl").open("a", encoding="utf-8") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--purpose", required=True, help="Question this test or observation answers")
    ap.add_argument("--method", required=True, help="Reproducible command or method, without secrets")
    ap.add_argument("--revision", help="Tested revision or input identity, defaults to current Git HEAD")
    ap.add_argument("--environment", help="Machine, filesystem and toolchain when relevant")
    ap.add_argument("--evidence", action="append", default=[], help="File under research/ or public URL")
    ap.add_argument("--note", help="Record a finding, limitation or decision without running a command")
    ap.add_argument("command", nargs=argparse.REMAINDER)
    a = ap.parse_args()
    cmd = a.command[1:] if a.command[:1] == ["--"] else a.command
    if bool(cmd) == bool(a.note):
        ap.error("Provide either --note or a command after --")
    for name in a.evidence:
        if not name.startswith("https://") and not (ROOT/name).resolve().is_relative_to(ROOT):
            ap.error("Evidence must be under research/ or an HTTPS URL")
    base = dict(id=uuid.uuid4().hex, purpose=a.purpose, method=a.method,
                revision=a.revision or git("rev-parse","HEAD") or "unknown",
                environment=a.environment or (platform.system()+" "+platform.machine()),
                evidence=a.evidence)
    if not a.revision:
        status=git("status","--porcelain")
        base["dirty"] = None if status is None else bool(status)
    start=utc()
    t=time.monotonic()
    if a.note:
        append(dict(base, event="observation", observed_utc=start, finding=a.note))
        return 0
    append(dict(base, event="started", started_utc=start))
    code=1
    problem=None
    try:
        code=subprocess.run(cmd).returncode
    except KeyboardInterrupt:
        code=130
        problem="interrupted"
    except OSError as e:
        code=127
        problem=e.strerror
        print(problem, file=sys.stderr)
    finally:
        hashes={}
        for name in a.evidence:
            p=ROOT/name
            if not name.startswith("https://") and p.is_file() and p.resolve().is_relative_to(ROOT):
                hashes[name]=hashlib.sha256(p.read_bytes()).hexdigest()
        append(dict(base, event="finished", started_utc=start, finished_utc=utc(),
                    elapsed_seconds=round(time.monotonic()-t,4), exit_code=code,
                    outcome="passed" if code==0 else "failed", problem=problem, sha256=hashes))
    return code if code>=0 else 128-code

if __name__=="__main__":
    sys.exit(main())
