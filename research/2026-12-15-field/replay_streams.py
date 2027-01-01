"""Replay the six authored patches concurrently in a personal disposable Vepo repo."""

from concurrent.futures import ThreadPoolExecutor
import json, os, re, sys, tempfile, subprocess
from pathlib import Path

if not __debug__:
    raise SystemExit("Assertions required")
binary = Path(sys.argv[1]).resolve()
manifest = json.loads(Path(__file__).with_name("pins.json").read_text())
parts = [
    "field-sync",
    "field-tools",
    "field-mcp",
    "field-routing",
    "field-evidence",
    "field-recovery-tests",
]


def files(n):
    pin = manifest[n]

    def cli(*args):
        return subprocess.check_output([binary, *args])

    paths = set(
        re.findall(
            r"^  \[T\d\] (\S+) ::", cli("diff", pin, "--ops-only").decode(), re.M
        )
    )
    assert paths
    return {p: cli("read", pin, p) for p in paths}


base = files("field-base")
expected = files("field-ready")
final = files("field-preview")
streams = {
    name: {p: b for p, b in files(name).items() if b != base.get(p)} for name in parts
}

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp).resolve()
    repo = root / "repo"
    repo.mkdir()
    env = dict(
        HOME=str(root),
        PATH=os.environ["PATH"],
        TMPDIR=str(root),
        GIT_CONFIG_NOSYSTEM="1",
        VEPO_EVENTS="off",
        VEPO_LEASE_AUTOSAVE_SECS="0",
        VEPO_SKELETON_DIR=str(root / "pool"),
        VEPO_CACHE_DIR=str(root / "cache"),
        VEPO_INDEX_DIR=str(root / "index"),
    )

    def run(*args, data=None):
        p = subprocess.run(
            args, cwd=repo, env=env, input=data, capture_output=True, timeout=90
        )
        if p.returncode:
            raise RuntimeError((args, p.stderr[-600:], p.stdout[-400:]))
        return p.stdout

    def cli(*args, data=None):
        return run(binary, *args, data=data)

    def batch(name, edits):
        cli(
            "edit",
            name,
            "--batch",
            "-",
            data=json.dumps(
                [dict(path=k, content=v.decode()) for k, v in sorted(edits.items())]
            ).encode(),
        )

    run(
        "tar",
        "-xf",
        "-",
        data=subprocess.check_output(["git", "archive", manifest["main"]]),
    )
    run("git", "init", "-q")
    run("git", "add", ".")
    run(
        "git",
        "-c",
        "user.name=Fixture",
        "-c",
        "user.email=fixture@example.invalid",
        "commit",
        "-qm",
        "base",
    )
    cli("init")
    cli("new", "foundation")
    batch("foundation", base)
    for part in parts:
        cli("fork", "foundation", part)

    def replay(name):
        slot = Path(cli("slot", "create", name).decode().strip())
        try:
            assert all((slot / k).read_bytes() == v for k, v in base.items())
            batch(name, streams[name])
            for _ in range(2):
                cli("slot", "sync", name)
            want = {**base, **streams[name]}
            for k, data in want.items():
                assert (slot / k).read_bytes() == data, (name, k, "disk")
                assert cli("read", name, k) == data, (name, k, "ref")
            return name, len(streams[name]), len(want)
        finally:
            cli("slot", "remove", name)

    with ThreadPoolExecutor(max_workers=len(parts)) as pool:
        for result in pool.map(replay, parts):
            print(result, flush=True)
    cli("compose", *parts, "--as", "joined", "--fail-on-conflict")
    for key, data in expected.items():
        assert cli("read", "joined", key) == data, key
    followup = {k: v for k, v in final.items() if v != expected.get(k)}
    assert set(followup) == {
        "crates/vepo-cli/src/lease.rs",
        "crates/vepo-cli/src/linux_watcher.rs",
        "crates/vepo-project/src/mac_skeleton.rs",
    }
    batch("joined", followup)
    for key, data in final.items():
        assert cli("read", "joined", key) == data, key
    print("Watcher and recovery updates plus all", len(final), "preview files verified")
    assert not run("git", "status", "--porcelain", "--untracked-files=no")
    print(
        "All six streams recomposed to",
        len(expected),
        "expected files. Tracked checkout unchanged.",
    )
