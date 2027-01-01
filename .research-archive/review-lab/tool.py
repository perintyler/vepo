"""PATH shim for trusted experiment participants. Keep command arguments private."""

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path


def main():
    arm, binary, *args = sys.argv[1:]
    started = time.monotonic()
    allowed = arm == "C" or (arm == "B" and "review" not in args)
    code = 64
    if allowed:
        code = subprocess.run([binary, *args]).returncode
    else:
        print("Vepo operation unavailable to this reviewer", file=sys.stderr)
    subcommand = args[0] if args and args[0].replace("-", "").isalpha() else "other"
    record = dict(
        subcommand=subcommand,
        allowed=allowed,
        exit_code=code,
        argv_sha256=hashlib.sha256(json.dumps(args).encode()).hexdigest(),
        elapsed=round(time.monotonic() - started, 3),
    )
    with (Path(os.environ["HOME"]) / "vepo-calls.jsonl").open("a") as f:
        f.write(json.dumps(record) + "\n")
    return code


if __name__ == "__main__":
    sys.exit(main())
