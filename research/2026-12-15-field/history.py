"""Find historical regression boundaries. Requires disposable bare clones as described in README.md."""

import ast
import io
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

cases = {
    "click": (
        "d1a80aa",
        "262bdf0",
        "93c6966",
        "tests/test_chain.py",
        "test_pipeline",
        "click",
        3,
    ),
    "packaging": (
        "c4d2b3a",
        "1676a10",
        "a33b294",
        "tests/test_version.py",
        "test_trimmed_release_hash",
        "packaging",
        2,
    ),
    "attrs": (
        "a961e9a",
        "89a890a",
        "c9150d2",
        "tests/test_slots.py",
        "test_slots_unpickle_is_backward_compatible",
        "attr",
        2,
    ),
}


def execute(*args, cwd=None):
    p = subprocess.run(args, cwd=cwd, check=False, capture_output=True)
    if p.returncode:
        raise RuntimeError((args, p.returncode, p.stdout[-400:], p.stderr[-600:]))
    return p.stdout


def g(repo, *args):
    return execute("git", "-C", repo, *args).decode().strip()


def run(repo, project, sha):
    _, _, fix, test, focus, pkg, n = cases[project]
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        archive = execute("git", "-C", repo, "archive", sha, "src")
        with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
            tar.extractall(work, filter="data")
        path = work / test
        path.parent.mkdir(exist_ok=True)
        src = execute("git", "-C", repo, "show", fix + ":" + test).decode()
        if project == "packaging":
            src = (
                "from packaging.version import Version, _TrimmedRelease\n"
                + "\n\n".join(
                    ast.get_source_segment(src, node)
                    for node in ast.parse(src).body
                    if isinstance(node, ast.FunctionDef) and node.name.startswith(focus)
                )
            )
        if project == "attrs":
            (work / "tests/__init__.py").touch()
            (work / "conftest.py").write_text(
                "import pytest\n@pytest.fixture(params=[True,False])\ndef frozen(request): return request.param\n"
            )
        if project == "click":
            (work / "tests/conftest.py").write_bytes(
                execute("git", "-C", repo, "show", fix + ":tests/conftest.py")
            )
        path.write_text(src)
        entry = """import sys, pathlib, pytest, json
import MODULE
root=pathlib.Path('src').resolve()
assert pathlib.Path(MODULE.__file__).is_relative_to(root)
rc=pytest.main(sys.argv[1:])
paths=[str(pathlib.Path(m.__file__).relative_to(root.parent)) for m in list(sys.modules.values()) if getattr(m,'__file__',None) and pathlib.Path(m.__file__).is_relative_to(root)]
pathlib.Path('imports.json').write_text(json.dumps(sorted(set(paths))))
sys.exit(rc)""".replace("MODULE", pkg)
        env = dict(
            PATH=os.environ["PATH"],
            HOME=tmp,
            TMPDIR=tmp,
            PYTHONPATH=str(work / "src"),
            PYTHONDONTWRITEBYTECODE="1",
            PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
            PYTHONHASHSEED="0",
        )
        result = subprocess.run(
            [
                sys.executable,
                "-B",
                "-c",
                entry,
                test,
                "-k",
                focus,
                "-q",
                "--tb=short",
                "-p",
                "no:cacheprovider",
            ],
            cwd=work,
            env=env,
            capture_output=True,
            text=True,
            timeout=40,
            check=False,
        )
        out = result.stdout + result.stderr
        if (
            result.returncode not in (0, 1)
            or not re.search(
                r"\b"
                + str(n)
                + (" failed" if result.returncode else " passed")
                + r"\b",
                out,
            )
            or "ERROR " in out
        ):
            raise RuntimeError((project, sha, out[-1600:]))
        return dict(
            sha=sha,
            bad=bool(result.returncode),
            imports=json.loads((work / "imports.json").read_text()),
            witness=[
                s.split(" - ")[0] for s in out.splitlines() if s.startswith("FAILED ")
            ],
        )


def mark(repo, name, sha, ledger):
    t = time.monotonic()
    entry = run(repo, name, sha)
    entry["seconds"] = round(time.monotonic() - t, 4)
    with ledger.open("a") as f:
        print(json.dumps(entry), file=f)
    return entry


def study(name, root, out):
    repo = root / name

    def git(*args):
        return g(repo, *args)

    end, expected, fix, _, _, _, _ = cases[name]
    window = git("rev-list", "--first-parent", "-n", "17", end).splitlines()[::-1]
    assert len(window) == 17
    truth = out / (name + "-audit.jsonl")
    if any(out.glob(name + "-*.jsonl")):
        raise FileExistsError("Use a fresh output directory for this project")
    rows = [mark(repo, name, sha, truth) for sha in window]
    fixed = mark(repo, name, git("rev-parse", fix), truth)
    assert not fixed["bad"] and not rows[0]["bad"] and rows[-1]["bad"]
    flags = [x["bad"] for x in rows]
    assert flags == sorted(flags)
    boundary = window[flags.index(True)]
    assert boundary.startswith(expected), (name, boundary)
    print(name, "first bad", boundary, flush=True)
    for trial in range(3):
        methods = ["git", "git-src", "graph", "git-imports"]
        for method in methods[trial:] + methods[:trial]:
            ledger = out / f"{name}-{trial}-{method}.jsonl"
            t = time.monotonic()
            low = mark(repo, name, window[0], ledger)
            high = mark(repo, name, window[-1], ledger)
            assert not low["bad"] and high["bad"]
            paths = sorted(set(low["imports"] + high["imports"]))
            if method == "graph":
                # Compress adjacent identical source trees. Weight every
                # distinct transition equally. Never consume the audit labels.
                trees = [git("rev-parse", sha + ":src") for sha in window]
                candidates = [
                    i for i in range(1, len(trees)) if trees[i] != trees[i - 1]
                ]
                while len(candidates) > 1:
                    mid = len(candidates) // 2
                    x = mark(repo, name, window[candidates[mid - 1]], ledger)
                    candidates = candidates[:mid] if x["bad"] else candidates[mid:]
                chosen = window[candidates[0]]
            else:
                with tempfile.TemporaryDirectory() as tmp:
                    execute(
                        "git",
                        "clone",
                        "--quiet",
                        "--shared",
                        "--no-checkout",
                        repo,
                        tmp,
                    )
                    filters = (
                        []
                        if method == "git"
                        else (["src"] if method == "git-src" else paths)
                    )
                    g(
                        tmp,
                        "bisect",
                        "start",
                        "--first-parent",
                        "--no-checkout",
                        window[-1],
                        window[0],
                        "--",
                        *filters,
                    )
                    if not re.search(
                        r"(?m)^# first[ _]bad[ _]commit:",
                        (Path(tmp) / ".git/BISECT_LOG").read_text(),
                    ):
                        g(
                            tmp,
                            "bisect",
                            "run",
                            sys.executable,
                            "-B",
                            str(Path(__file__).resolve()),
                            "step",
                            name,
                            str(ledger),
                        )
                    chosen = g(tmp, "rev-parse", "refs/bisect/bad")
            # Both sides of the proposed boundary must reproduce.
            parent = mark(repo, name, git("rev-parse", chosen + "^1"), ledger)
            bad = mark(repo, name, chosen, ledger)
            ok = (
                chosen == boundary
                and not parent["bad"]
                and bad["bad"]
                and bad["witness"] == high["witness"]
            )
            r = dict(
                project=name,
                trial=trial,
                method=method,
                first_bad=chosen,
                correct=ok,
                checks=len(ledger.read_text().splitlines()),
                seconds=round(time.monotonic() - t, 4),
            )
            print(r, flush=True)
            with (out / (name + "-results.jsonl")).open("a") as f:
                print(json.dumps(r), file=f)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    if sys.argv[1] == "step":
        try:
            cwd = Path.cwd()
            row = mark(
                cwd, sys.argv[2], g(cwd, "rev-parse", "BISECT_HEAD"), Path(sys.argv[3])
            )
        except Exception as e:
            print(e)
            sys.exit(128)
        sys.exit(int(row["bad"]))
    repo = Path(sys.argv[2]).resolve()
    if sys.argv[1] == "preflight":
        for name, (end, bad, fix, *_) in cases.items():
            for sha in (end + "~16", bad + "^", bad, end, fix):
                try:
                    print(name, sha, run(repo / name, name, sha)["bad"], flush=True)
                except Exception as e:
                    print(str(e)[-700:], flush=True)
    else:
        study(sys.argv[1], repo, Path(sys.argv[3]).resolve())
