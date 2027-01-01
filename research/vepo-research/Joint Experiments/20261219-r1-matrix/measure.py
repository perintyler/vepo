"""Repeat the released object-work regression on two compiled matrix sources."""
import json
import os
from pathlib import Path
import signal
import time

from run import bounded, digest, interrupted


def main():
    for sig in (signal.SIGHUP, signal.SIGTERM):
        signal.signal(sig, interrupted)
    root = Path(__file__).resolve().parent
    record = json.loads((root / "sources.json").read_text())
    cargo = Path.home() / ".cargo/bin/cargo"
    env = dict(os.environ, CARGO_HOME=str(root / "cargo-cache"), CARGO_PROFILE_DEV_DEBUG="0",
               CARGO_INCREMENTAL="0", GIT_CEILING_DIRECTORIES=str(root),
               PATH=str(cargo.parent) + os.pathsep + os.environ["PATH"])
    deadline = time.monotonic() + 180
    for arm in ("computation", "joined"):
        tree = root / arm
        for name, expected in record["arms"][arm]["files"].items():
            path = tree / name
            assert digest(path) == expected["sha256"], (arm, name)
            assert bool(path.stat().st_mode & 0o111) == expected["executable"], (arm, name)
        log = root / "results" / (arm + ".object-replay.log")
        code = bounded([str(cargo), "test", "--offline", "--locked", "-j", "2",
                        "-p", "vepo-project", "--lib", "object_replay", "--",
                        "--nocapture", "--test-threads=1"], tree, env, log, root, deadline)
        print(arm, "exit", code, "log sha256", digest(log), flush=True)
        if code:
            raise SystemExit(code)


if __name__ == "__main__":
    main()
