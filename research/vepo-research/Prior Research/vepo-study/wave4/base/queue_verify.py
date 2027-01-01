"""External verifier shared by the Git and Vepo queue benchmarks."""

import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def manifest(root, fixture):
    dirs = [root] if fixture else [root / "src", root / "tests"]
    files = {
        str(p.relative_to(root)): digest(p.read_bytes())
        for d in dirs
        for p in d.rglob("*")
        if p.is_file()
        and not any(x.startswith(".") or x == "__pycache__" for x in p.relative_to(root).parts)
    }
    if not fixture:
        files["pyproject.toml"] = digest((root / "pyproject.toml").read_bytes())
    return files


def identify(spec):
    actual = manifest(Path.cwd(), spec["case"] == "fixture6")
    expected = spec["base"].copy()
    chosen = ""
    for label, (path, sha) in spec["edits"].items():
        if actual.get(path) == sha:
            chosen += label
            expected[path] = sha
    if actual != expected:
        raise ValueError("unexpected tree: " + str(sorted(actual.items() ^ expected.items())[:5]))
    return chosen


def execute(spec, flake):
    env = dict(
        os.environ,
        PYTHONPATH=str(Path("src").resolve()),
        PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
        PYTHONDONTWRITEBYTECODE="1",
        SCHEDULED_FLAKE=str(int(flake)),
        PYTHONHASHSEED="0",
    )
    fixture = spec["case"] == "fixture6"
    args = (
        ["check.py"]
        if fixture
        else ["-m", "pytest", "tests", "-q", "--tb=short", "-p", "no:cacheprovider"]
    )
    proc = subprocess.run(
        [sys.executable, "-B", *args],
        env=env,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    log = proc.stdout
    if fixture and proc.returncode in (0, 17):
        return proc.returncode == 0, "fixture"
    if not fixture:
        if proc.returncode == 0 and re.search(
            r"\b" + ("910" if spec["case"] == "flake4" else "909") + r" passed\b", log
        ):
            return True, "suite"
        if proc.returncode == 1 and "FAILED tests/" in log:
            failure = next(l for l in log.splitlines() if l.startswith("FAILED tests/"))
            if flake and "test_scheduled_flake" not in failure:
                raise ValueError(failure)
            return False, failure.split(" - ")[0]
        if proc.returncode == 2 and "TypeError: cannot pickle 'mappingproxy' object" in log:
            return False, "incompatible namespace copy"
        if (
            proc.returncode in (2, 4)
            and "ImportError" in log
            and "cannot import name" in log
            and "jinja2.tests" in log
        ):
            return False, "broken provider import"
    raise RuntimeError(f"unexpected suite outcome {proc.returncode}: {log[-1600:]}")


def main(path):
    spec = json.loads(path.read_text())
    labels = identify(spec)
    events = path.with_suffix(".jsonl")
    flaky = spec["case"] == "flake4"
    # The flaky fixture has a clean combined batch. Detect parallel or unexpected execution.
    if flaky and labels != spec["labels"]:
        raise RuntimeError("flaky batch split before quorum")
    start = len(events.read_text().splitlines()) if flaky and events.exists() else 0
    votes = []
    for i in range(3 if flaky else 1):
        inject = flaky and (start + i + spec["round"]) % 5 == 0
        t = time.monotonic()
        ok, detail = execute(spec, inject)
        votes.append(ok)
        record = {
            "set": labels,
            "pass": ok,
            "witness": detail,
            "seconds": round(time.monotonic() - t, 5),
            "injected": inject,
        }
        # O_APPEND and one write so parallel queue workers have distinct ledger entries.
        with events.open("ab", buffering=0) as f:
            f.write((json.dumps(record) + "\n").encode())
    if identify(spec) != labels:
        raise ValueError("source changed during test")
    return 0 if sum(votes) > len(votes) // 2 else 17


if __name__ == "__main__":
    path = Path(sys.argv[1])
    try:
        sys.exit(main(path))
    except Exception as exc:
        path.with_suffix(".error").write_text(repr(exc))
        raise SystemExit(128) from exc
