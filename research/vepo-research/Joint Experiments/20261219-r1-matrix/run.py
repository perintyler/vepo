"""Build exact staged inputs one arm at a time on an approved runner."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import stat
import subprocess
import time

ARMS = ("control", "algebra", "computation", "joined")
TIME_LIMIT = 20 * 60
DISK_LIMIT = 16 * 1024**3
LOG_LIMIT = 8 * 1024**2
ARTIFACT_LIMIT = 280 * 1024**2


def digest(path):
    state = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            state.update(chunk)
    return state.hexdigest()


def metrics(path):
    total = 0
    for entry in path.rglob("*"):
        try:
            info = entry.stat()
        except FileNotFoundError:
            continue
        if stat.S_ISREG(info.st_mode):
            total += info.st_size
    return total


def interrupted(signum, _frame):
    raise SystemExit(f"Runner interrupted by signal {signum}")


def bounded(argv, directory, env, log, root, deadline):
    with log.open("w") as output:
        proc = subprocess.Popen(argv, cwd=directory, env=env, stdout=output,
                                stderr=subprocess.STDOUT, start_new_session=True)
        try:
            while proc.poll() is None:
                if time.monotonic() >= deadline or metrics(root) >= DISK_LIMIT or log.stat().st_size >= LOG_LIMIT:
                    raise RuntimeError(f"{log.name}: resource limit reached")
                time.sleep(2)
        finally:
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGTERM)
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid, signal.SIGKILL)
                    proc.wait()
    return proc.returncode


def main():
    for sig in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, interrupted)
    deadline = time.monotonic() + TIME_LIMIT
    root = Path(__file__).resolve().parent
    sources = json.loads((root / "sources.json").read_text())
    out = root / "results"
    out.mkdir()
    cache = root / "cargo-cache"
    cache.mkdir()
    registry = Path.home() / ".cargo" / "registry"
    for name in ("cache", "index"):
        if (registry / name).is_dir():
            shutil.copytree(registry / name, cache / "registry" / name)
    cargo = str(Path.home() / ".cargo" / "bin" / "cargo")
    env = dict(os.environ, CARGO_HOME=str(cache), CARGO_PROFILE_DEV_DEBUG="0",
               CARGO_INCREMENTAL="0", GIT_CEILING_DIRECTORIES=str(root),
               PATH=str(Path(cargo).parent) + os.pathsep + os.environ["PATH"])
    record = {"scope": "compiled artifact matrix", "source_manifest_sha256": digest(root / "sources.json"),
              "cargo": subprocess.check_output([cargo, "--version"], env=env, text=True).strip(),
              "rustc": subprocess.check_output([str(Path(cargo).with_name("rustc")), "--version"],
                                               env=env, text=True).strip(),
              "platform": subprocess.check_output(["sw_vers"], text=True).strip(), "arms": {}}
    (out / "builds.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    for arm in ARMS:
        directory = root / arm
        row = sources["arms"][arm]
        assert set(row["files"]) == {str(p.relative_to(directory)) for p in directory.rglob("*") if p.is_file()}, arm
        for name, expected in row["files"].items():
            path = directory / name
            assert digest(path) == expected["sha256"], name
            assert bool(path.stat().st_mode & 0o111) == expected["executable"], name
    upstream = root / ARMS[0]
    preflight = [cargo, "fetch", "--locked", "--target", "aarch64-apple-darwin"]
    code = bounded([*preflight, "--offline"], upstream, env, out / "fetch-offline.log", root, deadline)
    if code:
        code = bounded(preflight, upstream, env, out / "fetch.log", root, deadline)
    if code:
        raise SystemExit(f"Dependency fetch exited {code}")
    for arm in ARMS:
        directory = root / arm
        row = sources["arms"][arm]
        code = bounded([cargo, "build", "--offline", "--locked", "-j", "2", "--bin", "vepo"],
                       directory, env, out / (arm + ".build.log"), root, deadline)
        if code:
            raise SystemExit(f"{arm}: Cargo exited {code}")
        binary = out / (arm + ".vepo")
        shutil.copy2(directory / "target" / "debug" / "vepo", binary)
        record["arms"][arm] = {"revision": row["revision"], "files_verified": len(row["files"]),
                               "sha256": digest(binary), "bytes": binary.stat().st_size,
                               "version": subprocess.check_output([binary, "--version"], text=True).strip()}
        print(arm, record["arms"][arm], flush=True)
        if sum(entry["bytes"] for entry in record["arms"].values()) > ARTIFACT_LIMIT:
            raise SystemExit("Binary artifact bound exceeded")
        (out / "builds.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
