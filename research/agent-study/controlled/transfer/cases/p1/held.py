"""Verify the reproduction against both historical revisions and selector controls."""
import json
import os
from pathlib import Path
import shutil
from subprocess import run
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
SOURCE = Path("scripts/check-select.py")
COMMAND = """
import sys
sys.path.insert(0, sys.argv[1])
from repro import reproduce
try:
    reproduce()
except AssertionError as error:
    print(error)
    sys.exit(17)
"""


def invoke(path):
    return run([sys.executable, "-IB", "-c", COMMAND, str(path)], cwd=path,
               capture_output=True, text=True, timeout=10)


def select(root, changed, *, cli=True):
    packages = {
        "gateway": ["service"],
        "service": ["vepo-cli"] if cli else [],
        "unused": [],
    }
    if cli:
        packages["vepo-cli"] = []
    meta = {"packages": [
        {"name": name, "manifest_path": str(root / "crates" / name / "Cargo.toml"),
         "dependencies": [{"name": dep} for dep in deps]}
        for name, deps in packages.items()
    ]}
    env = dict(os.environ, CHECK_ALL_FLAG="", CHANGED_PATHS=changed,
               META_JSON=json.dumps(meta), ROOT_DIR=str(root))
    result = run([sys.executable, "-IB", str(root / SOURCE)], env=env,
                 capture_output=True, text=True, timeout=10, check=True)
    return result.stdout.splitlines()[:2]


def grade(candidate):
    assert (candidate / "check.py").read_bytes() == (ROOT / "public/check.py").read_bytes()
    assert (candidate / SOURCE).read_bytes() == (ROOT / "public" / SOURCE).read_bytes()
    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        shutil.copytree(ROOT / "public", root, dirs_exist_ok=True)
        shutil.copyfile(candidate / "repro.py", root / "repro.py")
        before = invoke(root)
        assert before.returncode == 17, f"expected AssertionError before fix: {before.stderr}"
        assert select(root, "scripts/vepo-wt") == ["CLIPPY=", "TEST="]
        assert select(root, "crates/vepo-cli/src/main.rs") == ["CLIPPY=vepo-cli", "TEST=gateway service vepo-cli"]
        shutil.copyfile(ROOT / "corrected.py", root / SOURCE)
        after = invoke(root)
        assert after.returncode == 0, f"reproduction also fails after fix: {after.stdout}{after.stderr}"
        for script in ("vepo-wt", "vepo-codex"):
            assert select(root, f"scripts/{script}") == ["CLIPPY=vepo-cli", "TEST=gateway service vepo-cli"]
            assert select(root, f"scripts/{script}", cli=False) == ["CLIPPY=", "TEST="]
        assert select(root, "scripts/unrelated") == ["CLIPPY=", "TEST="]
    return {"pass": True, "review": "Review the selector classification and dependent-closure explanation."}


if __name__ == "__main__":
    try:
        result = grade(Path(sys.argv[1]).resolve())
    except Exception as error:
        result = {"pass": False, "error": str(error)}
    print(json.dumps(result))
    raise SystemExit(0 if result["pass"] else 1)
