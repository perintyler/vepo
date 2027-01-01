"""Verify and execute the one provider-error regression on an approved Mac."""
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time

import run


def main():
    for sig in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, run.interrupted)
    root = Path(__file__).resolve().parent
    deadline = time.monotonic() + 8 * 60
    run.DISK_LIMIT = 4 * 1024**3
    recipe = json.loads((root / "sources.json").read_text())["arms"]["provider"]
    source = root / "provider"
    for name, expected in recipe["files"].items():
        path = source / name
        assert run.digest(path) == expected["sha256"], name
        assert bool(path.stat().st_mode & 0o111) == expected["executable"], name
    cache = root / "cargo-cache"
    cache.mkdir()
    for name in ("cache", "index"):
        registry = Path.home() / ".cargo" / "registry" / name
        if registry.is_dir():
            shutil.copytree(registry, cache / "registry" / name)
    cargo = Path.home() / ".cargo/bin/cargo"
    env = dict(os.environ, CARGO_HOME=str(cache), CARGO_PROFILE_DEV_DEBUG="0",
               CARGO_INCREMENTAL="0", GIT_CEILING_DIRECTORIES=str(root),
               PATH=str(cargo.parent) + os.pathsep + os.environ["PATH"])
    print("verified", recipe["revision"], len(recipe["files"]), flush=True)
    rustc = subprocess.check_output([cargo.with_name("rustc"), "--version"], env=env, text=True).strip()
    print(rustc, flush=True)
    fetch = [cargo, "fetch", "--locked", "--target", "aarch64-apple-darwin"]
    if run.bounded([*fetch, "--offline"], source, env, root / "native-fetch-offline.log", root, deadline):
        code = run.bounded(fetch, source, env, root / "native-fetch.log", root, deadline)
        if code:
            raise SystemExit(code)
    log = root / "native-provider.log"
    code = run.bounded([cargo, "test", "--offline", "--locked", "-j", "2", "-p", "vepo-core", "--lib",
                        "dominating_head_still_observes_an_unreadable_side_branch", "--", "--test-threads=1"],
                       source, env, log, root, deadline)
    print(f"test exit {code} log sha256 {run.digest(log)}", flush=True)
    raise SystemExit(code)


if __name__ == "__main__":
    main()
