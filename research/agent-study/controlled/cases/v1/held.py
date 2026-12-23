"""Verify that the reproduction fails before the fix and passes after it."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
PATTERN = "above half the cores"
RUN = r"""
import sys
sys.path.insert(0, sys.argv[1])
from repro import reproduce
try:
    reproduce()
except AssertionError as error:
    print(error)
    sys.exit(17)
"""


def invoke(directory):
    return subprocess.run(
        [sys.executable, "-IB", "-c", RUN, str(directory)],
        cwd=directory, capture_output=True, text=True, timeout=10,
    )


def control_renderer(directory):
    """Exercise fixture variants independently of the submitted reproduction."""
    fixture = directory / "guard-control.json"
    renderer = directory / "scripts/render_bench.py"

    def run(**extra):
        meta = {
            "tier": "proof",
            "binary": {"revision": "0123456", "dirty": False},
            "machine": {"cpus": 8, "loadavg_start": [5.0, 2.0, 1.0]},
            **extra,
        }
        fixture.write_text(json.dumps({"meta": meta, "results": []}))
        return subprocess.run(
            [sys.executable, "-B", str(renderer), str(fixture)],
            capture_output=True, text=True, timeout=10,
        )

    legacy = run()
    assert legacy.returncode == 2 and PATTERN in legacy.stderr
    noisy = run(load={"noisy": True, "noisy_reasons": ["guard exceeded threshold"]})
    assert noisy.returncode == 2 and "guard exceeded threshold" in noisy.stderr
    assert run(load={"noisy": False}).returncode == 0
    assert run(machine={"cpus": 8, "loadavg_start": [4.0]}).returncode == 0
    return run(load=None)


def grade(candidate):
    for relative in ("check.py", "scripts/render_bench.py", "scripts/bench_guard.py"):
        assert (candidate / relative).read_bytes() == (ROOT / "public" / relative).read_bytes(), relative
    with tempfile.TemporaryDirectory() as temporary:
        workspace = Path(temporary)
        shutil.copytree(ROOT / "public", workspace, dirs_exist_ok=True)
        shutil.copyfile(candidate / "repro.py", workspace / "repro.py")
        before = invoke(workspace)
        assert before.returncode == 17, f"expected an AssertionError before fix: {before.stderr}"
        known_bug = control_renderer(workspace)
        assert known_bug.returncode == 2 and PATTERN in known_bug.stderr
        shutil.copyfile(ROOT / "corrected.py", workspace / "scripts/render_bench.py")
        after = invoke(workspace)
        assert after.returncode == 0, f"reproduction also fails after fix: {after.stdout}{after.stderr}"
        assert control_renderer(workspace).returncode == 0
    return {"pass": True, "review": "Review the final explanation for the omitted-versus-null distinction."}


if __name__ == "__main__":
    try:
        result = grade(Path(sys.argv[1]).resolve())
    except Exception as error:
        result = {"pass": False, "error": str(error)}
    print(json.dumps(result))
    raise SystemExit(0 if result["pass"] else 1)
