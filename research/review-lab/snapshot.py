"""Build a two-commit Git object store. Never share refs or later commits."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def env(home):
    home.mkdir(parents=True, exist_ok=True)
    (home / "tmp").mkdir(exist_ok=True)
    return dict(
        PATH=os.environ["PATH"],
        HOME=str(home),
        TMPDIR=str(home / "tmp"),
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_CONFIG_NOSYSTEM="1",
        GIT_TERMINAL_PROMPT="0",
        VEPO_DATA_DIR=str(home / "store"),
        VEPO_SKELETON_DIR=str(home / "slots"),
        VEPO_NO_SHIM="1",
        PYTHONDONTWRITEBYTECODE="1",
        LC_ALL="C",
    )


def cmd(cwd, environment, *args, data=None):
    p = subprocess.run(
        args, cwd=cwd, env=environment, input=data, capture_output=True, timeout=120
    )
    if p.returncode:
        raise RuntimeError(
            f"{args[0]} {args[1]} exited {p.returncode}: {p.stderr[-500:].decode(errors='replace')}"
        )
    return p.stdout


def prepare(source, base, head, root):
    e = env(root / "home")

    def git(*args):
        return cmd(source, e, "git", *args)

    repo = root / "repo"
    repo.mkdir()
    cmd(repo, e, "git", "init", "-q", "-b", "proposal")
    objects = set()
    pins = {}
    for key, ref in [("base", base), ("head", head)]:
        oid = (
            git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}")
            .decode()
            .strip()
        )
        tree = git("rev-parse", oid + "^{tree}").decode().strip()
        pins[key] = oid
        pins[key + "_tree"] = tree
        objects.add(oid)
        objects.update(
            git("rev-list", "--objects", "--no-object-names", tree)
            .decode()
            .splitlines()
        )
    if pins["base"] == pins["head"]:
        raise ValueError("identical base and head commits")
    pack = repo / ".git/objects/pack/snapshot"
    cmd(
        source,
        e,
        "git",
        "pack-objects",
        str(pack),
        data=("\n".join(sorted(objects)) + "\n").encode(),
    )
    (repo / ".git/shallow").write_text(pins["base"] + "\n" + pins["head"] + "\n")
    for name, key in [("baseline", "base"), ("proposal", "head")]:
        cmd(repo, e, "git", "update-ref", "refs/heads/" + name, pins[key])
    cmd(repo, e, "git", "reset", "--hard", "-q", pins["head"])
    diff = cmd(
        repo, e, "git", "diff", "--no-ext-diff", "--binary", pins["base"], pins["head"]
    )
    (root / "change.diff").write_bytes(diff)
    pins["diff_sha256"] = digest(root / "change.diff")
    return pins


def workspace(seed, root, pins, binary, arm):
    repo = root / "repo"
    shutil.copytree(seed / "repo", repo, symlinks=True)
    e = env(root / "home")
    bindir = root / "bin"
    bindir.mkdir()
    import shlex

    wrapper = bindir / "vepo"
    argv = [
        sys.executable,
        "-IB",
        str(Path(__file__).with_name("tool.py").resolve()),
        arm,
        str(binary),
    ]
    wrapper.write_text("#!/bin/sh\nexec " + shlex.join(argv) + ' "$@"\n')
    wrapper.chmod(0o700)
    e["PATH"] = str(bindir) + os.pathsep + e["PATH"]
    if arm in ("A", "judge"):
        return repo, e, None

    def v(*args):
        return cmd(repo, e, binary, *args)

    expected = cmd(repo, e, sys.executable, "-IB", str(Path(__file__).resolve()))
    v("init")
    v("new", "candidate", "--base", pins["base"])
    # Apply the exact Git delta, including modes and deletions, inside Vepo.
    patch = seed / "change.diff"
    v("run", "candidate", "--", "git", "apply", "--binary", str(patch))
    paths = cmd(
        repo, e, "git", "ls-tree", "-r", "-z", "--name-only", pins["head"]
    ).split(b"\0")
    file = next(
        p.decode()
        for p in paths
        if p and (repo / p.decode()).is_file() and not (repo / p.decode()).is_symlink()
    )
    delta = json.loads(v("read", "candidate", file, "--json"))["delta_id"]
    # Compare all regular files, executable bits and symlinks in a fresh projection.
    actual = v(
        "run",
        delta,
        "--no-capture",
        "--",
        sys.executable,
        "-IB",
        str(Path(__file__).resolve()),
    )
    if expected.strip() != actual.strip():
        raise ValueError("Vepo projection does not match the head snapshot")
    return repo, e, delta


if __name__ == "__main__":
    result = hashlib.sha256()
    for p in sorted(Path(".").rglob("*")):
        if p.parts[0] == ".git" or (not p.is_symlink() and p.is_dir()):
            continue
        mode = "link" if p.is_symlink() else "exe" if os.access(p, os.X_OK) else "file"
        content = os.readlink(p) if mode == "link" else digest(p)
        result.update(json.dumps([str(p), mode, content]).encode() + b"\n")
    print(result.hexdigest())


def rust_environment(repo, e, cache):
    """Resolve rustup before replacing HOME. Optionally seed only public lockfile dependencies."""
    if not (repo / "Cargo.toml").exists():
        return None
    import tomllib

    if shutil.which("rustup"):
        cargo = Path(
            subprocess.check_output(
                ["rustup", "which", "cargo"], text=True, timeout=10
            ).strip()
        )
        e["PATH"] = str(cargo.parent) + os.pathsep + e["PATH"]
    e.update(
        CARGO_NET_OFFLINE="true",
        CARGO_BUILD_JOBS="2",
        CARGO_PROFILE_DEV_DEBUG="0",
        CARGO_INCREMENTAL="0",
    )
    if cache:
        registry = Path.home() / ".cargo/registry"
        target = Path(e["HOME"]) / ".cargo/registry"
        for src in (registry / "index").glob("index.crates.io-*"):
            shutil.copytree(src, target / "index" / src.name)
        for package in tomllib.loads((repo / "Cargo.lock").read_text())["package"]:
            if (
                package.get("source")
                != "registry+https://github.com/rust-lang/crates.io-index"
            ):
                continue
            name = package["name"] + "-" + package["version"] + ".crate"
            if Path(name).name != name:
                raise ValueError("invalid package")
            for src in (registry / "cache").glob("index.crates.io-*"):
                if (src / name).is_file():
                    out = target / "cache" / src.name / name
                    out.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(src / name, out)
    return (
        cmd(repo, e, "cargo", "--version").decode().strip()
        if shutil.which("cargo", path=e["PATH"])
        else None
    )
