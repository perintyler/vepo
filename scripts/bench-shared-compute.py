#!/usr/bin/env python3
"""Benchmark harness comparing strong Git baselines against Vepo's Shared Computation Architecture.

Zero external dependencies (Python 3.9+ standard library only).

Usage:
    python3 scripts/bench-shared-compute.py \\
        --vepo ./target/release/vepo \\
        --out /tmp/vepo-sc-bench \\
        [--candidates 1,3,5,10] \\
        [--jobs 1,2,4,8] \\
        [--repeats 3]
"""

# Keep benchmark runs out of the user's real ~/.local/share/vepo/events
import atexit as _vepo_atexit
import os as _vepo_os
import shutil as _vepo_shutil
import tempfile as _vepo_tempfile

if not _vepo_os.environ.get("VEPO_DATA_DIR"):
    _vepo_data_dir = _vepo_tempfile.mkdtemp(prefix="vepo-sc-bench-data-")
    _vepo_os.environ["VEPO_DATA_DIR"] = _vepo_data_dir
    _vepo_atexit.register(_vepo_shutil.rmtree, _vepo_data_dir, True)

import argparse
import ast
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import queue
import resource
import shutil
import socket
import statistics
import subprocess
import sys
import tempfile
import time
from typing import Any, Dict, List, Optional, Sequence, Tuple


# ---------------------------------------------------------------------------
# Environment & Process Helpers
# ---------------------------------------------------------------------------

STRIPPED_VEPO_ENV_VARS = (
    "VEPO_DELTA",
    "VEPO_TASK",
    "VEPO_SLOT_DIR",
    "VEPO_LEASE_SOCK",
    "VEPO_MOUNT_PATH",
    "VEPO_MANIFEST",
)


def clean_env(extra: Optional[Dict[str, str]] = None) -> Dict[str, str]:
    env = dict(os.environ)
    for k in STRIPPED_VEPO_ENV_VARS:
        env.pop(k, None)
    # Use the same interpreter and Python settings as the isolated compute jobs.
    for key in list(env):
        if key.startswith("PYTHON"):
            del env[key]
    env["PYTHONHASHSEED"] = "0"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if extra:
        env.update(extra)
    return env


def run_cmd(
    cmd: Sequence[str],
    cwd: Path,
    env: Dict[str, str],
    *,
    check: bool = True,
    input_bytes: Optional[bytes] = None,
) -> subprocess.CompletedProcess:
    return subprocess.run(
        list(cmd),
        cwd=str(cwd),
        env=env,
        input=input_bytes,
        capture_output=True,
        check=check,
    )


def children_cpu_ms() -> float:
    ru = resource.getrusage(resource.RUSAGE_CHILDREN)
    return (ru.ru_utime + ru.ru_stime) * 1000.0


def percentile(values: Sequence[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = max(0, min(len(ordered) - 1, math.ceil(len(ordered) * pct / 100.0) - 1))
    return ordered[idx]


def summarize_ms(values: Sequence[float]) -> Dict[str, Any]:
    if not values:
        return {"median_ms": 0.0, "p95_ms": 0.0, "min_ms": 0.0, "max_ms": 0.0, "samples_ms": []}
    rounded = [round(v, 3) for v in values]
    return {
        "median_ms": round(statistics.median(values), 3),
        "p95_ms": round(percentile(values, 95.0), 3),
        "min_ms": round(min(values), 3),
        "max_ms": round(max(values), 3),
        "samples_ms": rounded,
    }


def dir_disk_usage(root: Path) -> Dict[str, int]:
    """Return deduplicated logical bytes, physical allocated bytes (st_blocks * 512), and file count."""
    if not root.exists():
        return {"logical_bytes": 0, "physical_bytes": 0, "files": 0}
    seen_inodes = set()
    logical = 0
    physical = 0
    files = 0
    for dirpath, _dirnames, filenames in os.walk(root, followlinks=False):
        for fname in filenames:
            fpath = os.path.join(dirpath, fname)
            try:
                st = os.lstat(fpath)
            except OSError:
                continue
            files += 1
            key = (st.st_dev, st.st_ino)
            if key in seen_inodes:
                continue
            seen_inodes.add(key)
            logical += st.st_size
            physical += getattr(st, "st_blocks", 0) * 512
    return {
        "logical_bytes": logical,
        "physical_bytes": physical,
        "files": files,
    }


def hash_directory_outputs(root: Path, rel_dirs: Sequence[str]) -> Dict[str, str]:
    """Compute deterministic SHA-256 map for all files under the given relative output directories."""
    hashes: Dict[str, str] = {}
    for rel in rel_dirs:
        base = root / rel
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            if p.is_file():
                rel_path = p.relative_to(root).as_posix()
                hashes[rel_path] = hashlib.sha256(p.read_bytes()).hexdigest()
    return hashes


def collect_hardware_metadata(vepo_bin: Path, env: Dict[str, str]) -> Dict[str, Any]:
    meta: Dict[str, Any] = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "hostname": socket.gethostname(),
        "system": platform.system(),
        "release": platform.release(),
        "machine": platform.machine(),
        "python_version": platform.python_version(),
        "python_executable": sys.executable,
        "python_sha256": hashlib.sha256(Path(sys.executable).read_bytes()).hexdigest(),
        "vepo_sha256": hashlib.sha256(vepo_bin.read_bytes()).hexdigest(),
        "cpu_count_logical": os.cpu_count() or 1,
        "vepo_binary": str(vepo_bin),
    }
    if platform.system() == "Darwin":
        for key, cmd in (
            ("macos_version", ["sw_vers", "-productVersion"]),
            ("macos_build", ["sw_vers", "-buildVersion"]),
            ("cpu_model", ["sysctl", "-n", "machdep.cpu.brand_string"]),
            ("cpu_count_physical", ["sysctl", "-n", "hw.physicalcpu"]),
            ("memory_bytes", ["sysctl", "-n", "hw.memsize"]),
        ):
            try:
                p = subprocess.run(cmd, capture_output=True, text=True, check=True)
                meta[key] = p.stdout.strip()
            except Exception:
                pass
    else:
        try:
            with open("/proc/cpuinfo", "r", encoding="utf-8") as f:
                for line in f:
                    if line.startswith("model name"):
                        meta["cpu_model"] = line.split(":", 1)[1].strip()
                        break
        except Exception:
            pass
    for key, cmd in (
        ("git_version", ["git", "--version"]),
        ("vepo_version", [str(vepo_bin), "--version"]),
    ):
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, env=env, check=True)
            meta[key] = p.stdout.strip()
        except Exception:
            meta[key] = "unknown"
    return meta


# ---------------------------------------------------------------------------
# Deterministic Multi-Package Synthetic Repository Generator
# ---------------------------------------------------------------------------

CORE_BUILD_PY = '''#!/usr/bin/env python3
"""Deterministic CPU-bound schema validator & codegen for package `core/`."""

import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCHEMAS_DIR = ROOT / "schemas"
SRC_DIR = ROOT / "src"
DIST_DIR = ROOT / "dist"

# Tuned for ~250-350ms real CPU work on modern Apple Silicon / x86_64
PBKDF2_ITERS_PER_MODULE = 150_000


def canonical_source_digest(path: Path) -> str:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    canonical = ast.unparse(tree).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def main() -> int:
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    modules = {}
    schema_files = sorted(SCHEMAS_DIR.glob("mod_*.json"))
    for sf in schema_files:
        data = json.loads(sf.read_text(encoding="utf-8"))
        name = data["module"]
        src_file = SRC_DIR / f"{name}.py"
        src_digest = canonical_source_digest(src_file)
        payload = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")
        # Real deterministic CPU-bound verification & key derivation
        proof = hashlib.pbkdf2_hmac(
            "sha256",
            payload + src_digest.encode("ascii"),
            b"vepo-core-schema-v1",
            PBKDF2_ITERS_PER_MODULE,
        ).hex()
        modules[name] = {
            "version": data["version"],
            "weight": data["weight"],
            "fields": data["fields"],
            "src_digest": src_digest,
            "proof": proof,
        }

    bundle = {
        "package": "core",
        "module_count": len(modules),
        "total_weight": sum(m["weight"] for m in modules.values()),
        "modules": modules,
    }
    bundle_bytes = (json.dumps(bundle, sort_keys=True, indent=2) + "\\n").encode("utf-8")
    (DIST_DIR / "bundle.json").write_bytes(bundle_bytes)

    lines = [
        "# Auto-generated by core/build.py — deterministic output",
        f"CORE_MODULE_COUNT = {bundle['module_count']}",
        f"CORE_TOTAL_WEIGHT = {bundle['total_weight']}",
        "CORE_PROOFS = {",
    ]
    for name in sorted(modules):
        lines.append(f"    {name!r}: {modules[name]['proof']!r},")
    lines.append("}")
    lines.append("")
    lines.append("def core_checksum() -> str:")
    lines.append("    import hashlib")
    lines.append("    h = hashlib.sha256()")
    lines.append("    for k in sorted(CORE_PROOFS):")
    lines.append("        h.update(k.encode('ascii'))")
    lines.append("        h.update(CORE_PROOFS[k].encode('ascii'))")
    lines.append("    return h.hexdigest()")
    lines.append("")
    gen_bytes = ("\\n".join(lines)).encode("utf-8")
    (DIST_DIR / "generated_core.py").write_bytes(gen_bytes)

    manifest = {
        "bundle.json": hashlib.sha256(bundle_bytes).hexdigest(),
        "generated_core.py": hashlib.sha256(gen_bytes).hexdigest(),
    }
    (DIST_DIR / "manifest.json").write_bytes(
        (json.dumps(manifest, sort_keys=True, indent=2) + "\\n").encode("utf-8")
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''

SDK_LOGIC_PY_TEMPLATE = '''"""SDK core transformation logic."""
{extra_comment}
TRANSFORM_FACTOR = {factor}
SDK_PROTOCOL_VERSION = 1


def transform_value(x: int, total_weight: int) -> int:
    return (x * TRANSFORM_FACTOR) + (total_weight % 97)


def normalize_tag(tag: str) -> str:
    return tag.strip().lower().replace(" ", "_")
'''

SDK_VALIDATORS_PY = '''"""SDK payload validators."""


def validate_request(payload: dict) -> bool:
    if not isinstance(payload, dict):
        return False
    return isinstance(payload.get("value"), int) and isinstance(payload.get("tag"), str)
'''

SDK_BUILD_PY = '''#!/usr/bin/env python3
"""Deterministic CPU-bound builder for package `sdk/` depending on `core/dist/`.

Parses Python sources via `ast.parse` + `ast.unparse` so comment-only edits
produce bit-for-bit identical `sdk/dist/` outputs (enabling Early Cutoff),
while semantic edits produce distinct `sdk/dist/` outputs.
"""

import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
CORE_BUNDLE = REPO / "core" / "dist" / "bundle.json"
SRC_DIR = ROOT / "src"
DIST_DIR = ROOT / "dist"

# Tuned for ~250-350ms real CPU work on modern Apple Silicon / x86_64
PBKDF2_ITERS = 2_800_000


def canonical_py(path: Path) -> str:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    return ast.unparse(tree) + "\\n"


def main() -> int:
    if not CORE_BUNDLE.exists():
        raise FileNotFoundError(f"Missing core build output: {CORE_BUNDLE}")
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    core_data = json.loads(CORE_BUNDLE.read_text(encoding="utf-8"))
    config = json.loads((SRC_DIR / "config.json").read_text(encoding="utf-8"))

    # Canonical AST strips comments & formatting differences -> Early Cutoff!
    logic_src = canonical_py(SRC_DIR / "logic.py")
    validators_src = canonical_py(SRC_DIR / "validators.py")

    combined_input = (
        json.dumps(core_data, sort_keys=True, separators=(",", ":"))
        + json.dumps(config, sort_keys=True, separators=(",", ":"))
        + logic_src
        + validators_src
    ).encode("utf-8")

    sdk_signature = hashlib.pbkdf2_hmac(
        "sha256",
        hashlib.sha256(combined_input).digest(),
        b"vepo-sdk-compile-v1",
        PBKDF2_ITERS,
    ).hex()

    compiled_py = (
        "# Auto-generated by sdk/build.py — canonical AST output\\n"
        f"SDK_SIGNATURE = {sdk_signature!r}\\n"
        f"CORE_TOTAL_WEIGHT = {core_data['total_weight']}\\n"
        f"CORE_MODULE_COUNT = {core_data['module_count']}\\n\\n"
        + logic_src
        + "\\n"
        + validators_src
    ).encode("utf-8")
    (DIST_DIR / "sdk_compiled.py").write_bytes(compiled_py)

    sdk_bundle = {
        "package": "sdk",
        "sdk_signature": sdk_signature,
        "core_total_weight": core_data["total_weight"],
        "core_module_count": core_data["module_count"],
        "config": config,
    }
    bundle_bytes = (json.dumps(sdk_bundle, sort_keys=True, indent=2) + "\\n").encode("utf-8")
    (DIST_DIR / "sdk_bundle.json").write_bytes(bundle_bytes)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''

APP_HANDLER_PY_TEMPLATE = '''"""Application request handler (candidate implementation: {candidate_name})."""

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "core" / "dist"))
sys.path.insert(0, str(REPO / "sdk" / "dist"))

import generated_core
import sdk_compiled

STRATEGY_NAME = {candidate_name!r}
STRATEGY_SALT = {salt}


def handle_request(payload: dict) -> dict:
    if not sdk_compiled.validate_request(payload):
        raise ValueError("invalid payload")
    val = payload["value"]
    tag = sdk_compiled.normalize_tag(payload["tag"])
    transformed = sdk_compiled.transform_value(val, generated_core.CORE_TOTAL_WEIGHT)
    {behavior_code}
    return {{
        "strategy": STRATEGY_NAME,
        "tag": tag,
        "result": transformed,
        "sdk_sig": sdk_compiled.SDK_SIGNATURE[:16],
        "core_modules": generated_core.CORE_MODULE_COUNT,
    }}
'''

APP_TEST_COMMON_PY = '''"""Shared test suite verifying core/dist and sdk/dist invariants.

Does NOT depend on app/handler.py — shareable across all competing app candidates!
"""

import hashlib
import json
from pathlib import Path
import sys
import unittest

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "core" / "dist"))
sys.path.insert(0, str(REPO / "sdk" / "dist"))

import generated_core
import sdk_compiled

PBKDF2_ITERS = 1_800_000


class TestSharedCoreAndSdk(unittest.TestCase):
    def test_core_bundle_integrity(self):
        bundle = json.loads((REPO / "core" / "dist" / "bundle.json").read_text(encoding="utf-8"))
        self.assertEqual(bundle["module_count"], 10)
        self.assertEqual(bundle["total_weight"], generated_core.CORE_TOTAL_WEIGHT)
        self.assertEqual(len(generated_core.CORE_PROOFS), 10)
        self.assertEqual(len(generated_core.core_checksum()), 64)

    def test_sdk_compiled_contract(self):
        self.assertEqual(sdk_compiled.CORE_MODULE_COUNT, 10)
        self.assertTrue(sdk_compiled.validate_request({"value": 7, "tag": " Hello "}))
        self.assertFalse(sdk_compiled.validate_request({"value": "bad", "tag": "x"}))
        self.assertEqual(sdk_compiled.normalize_tag(" Hello World "), "hello_world")
        # Real deterministic CPU verification work
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            sdk_compiled.SDK_SIGNATURE.encode("ascii"),
            b"vepo-common-test-v1",
            PBKDF2_ITERS,
        ).hex()
        self.assertEqual(len(digest), 64)


if __name__ == "__main__":
    unittest.main()
'''

APP_TEST_APP_PY_TEMPLATE = '''"""Candidate-specific application handler test suite."""

import hashlib
from pathlib import Path
import sys
import unittest

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "app"))
sys.path.insert(0, str(REPO / "core" / "dist"))
sys.path.insert(0, str(REPO / "sdk" / "dist"))

import generated_core
import handler
import sdk_compiled

EXPECTED_FACTOR = {expected_factor}
PBKDF2_ITERS = 1_000_000


class TestAppHandler(unittest.TestCase):
    def test_handler_results(self):
        weight_mod = generated_core.CORE_TOTAL_WEIGHT % 97
        for i in range(1, 25):
            out = handler.handle_request({{"value": i, "tag": f"Req {{i}}"}})
            self.assertEqual(out["tag"], f"req_{{i}}")
            self.assertEqual(out["core_modules"], 10)
            self.assertEqual(out["result"], (i * EXPECTED_FACTOR) + weight_mod)
        # Real deterministic CPU verification work
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            (handler.STRATEGY_NAME + sdk_compiled.SDK_SIGNATURE).encode("utf-8"),
            b"vepo-app-test-v1",
            PBKDF2_ITERS,
        ).hex()
        self.assertEqual(len(digest), 64)

    def test_invalid_payload_rejected(self):
        with self.assertRaises(ValueError):
            handler.handle_request({{"value": "not-an-int", "tag": "x"}})


if __name__ == "__main__":
    unittest.main()
'''

TINY_STEP_SCRIPT = '''#!/usr/bin/env python3
"""~5ms micro-task used in Scenario 5 zero-sharing overhead probe."""
import hashlib, pathlib, sys
root = pathlib.Path(__file__).resolve().parent.parent
src = root / sys.argv[1]
out = root / sys.argv[2]
out.parent.mkdir(parents=True, exist_ok=True)
h = hashlib.sha256(src.read_bytes()).hexdigest()
out.write_text(h + "\\n", encoding="utf-8")
'''

def make_input_spec(prefixes: Sequence[str]) -> Dict[str, Any]:
    return {"PathPrefixes": list(prefixes)}


def build_standard_compute_plan() -> Dict[str, Any]:
    return {
        "steps": [
            {
                "name": "core:build",
                "command": [sys.executable, "core/build.py"],
                "inputs": make_input_spec(["core/build.py", "core/schemas", "core/src"]),
                "outputs": ["core/dist"],
                "deps": [],
                "env": {"PYTHONHASHSEED": "0"},
                "cacheable": True,
            },
            {
                "name": "sdk:build",
                "command": [sys.executable, "sdk/build.py"],
                "inputs": make_input_spec(["sdk/build.py", "sdk/src"]),
                "outputs": ["sdk/dist"],
                "deps": ["core:build"],
                "env": {"PYTHONHASHSEED": "0"},
                "cacheable": True,
            },
            {
                "name": "app:test_common",
                "command": [sys.executable, "-m", "unittest", "app/tests/test_common.py"],
                "inputs": make_input_spec(["app/tests/test_common.py"]),
                "outputs": [],
                "deps": ["core:build", "sdk:build"],
                "env": {"PYTHONHASHSEED": "0"},
                "cacheable": True,
            },
            {
                "name": "app:test_app",
                "command": [sys.executable, "-m", "unittest", "app/tests/test_app.py"],
                "inputs": make_input_spec(["app/handler.py", "app/tests/test_app.py"]),
                "outputs": [],
                "deps": ["core:build", "sdk:build"],
                "env": {"PYTHONHASHSEED": "0"},
                "cacheable": True,
            },
        ]
    }


def build_tiny_compute_plan() -> Dict[str, Any]:
    return {
        "steps": [
            {
                "name": "tiny:core",
                "command": [sys.executable, "-S", "tools/tiny_step.py", "core/src/mod_00.py", "core/dist/tiny.txt"],
                "inputs": make_input_spec(["tools/tiny_step.py", "core/src/mod_00.py"]),
                "outputs": ["core/dist"],
                "deps": [],
                "env": {"PYTHONHASHSEED": "0"},
                "cacheable": True,
            },
            {
                "name": "tiny:sdk",
                "command": [sys.executable, "-S", "tools/tiny_step.py", "sdk/src/logic.py", "sdk/dist/tiny.txt"],
                "inputs": make_input_spec(["tools/tiny_step.py", "sdk/src/logic.py"]),
                "outputs": ["sdk/dist"],
                "deps": ["tiny:core"],
                "env": {"PYTHONHASHSEED": "0"},
                "cacheable": True,
            },
            {
                "name": "tiny:app",
                "command": [sys.executable, "-S", "tools/tiny_step.py", "app/handler.py", "app/dist/tiny.txt"],
                "inputs": make_input_spec(["tools/tiny_step.py", "app/handler.py"]),
                "outputs": ["app/dist"],
                "deps": ["tiny:sdk"],
                "env": {"PYTHONHASHSEED": "0"},
                "cacheable": True,
            },
        ]
    }


STANDARD_COMPUTE_PLAN = build_standard_compute_plan()
TINY_COMPUTE_PLAN = build_tiny_compute_plan()


def render_handler(name: str, salt: int, fail_mode: Optional[str] = None) -> str:
    if fail_mode == "wrong_result":
        behavior = "transformed = transformed + 1  # intentional bug: off-by-one"
    elif fail_mode == "exception":
        behavior = 'raise ValueError("intentional candidate failure")'
    else:
        behavior = f"_noop = (val + {salt}) - (val + {salt})"
    return APP_HANDLER_PY_TEMPLATE.format(
        candidate_name=name,
        salt=salt,
        behavior_code=behavior,
    )


def render_sdk_logic(factor: int = 2, extra_comment: str = "") -> str:
    comment_block = f"\n# {extra_comment}\n" if extra_comment else ""
    return SDK_LOGIC_PY_TEMPLATE.format(factor=factor, extra_comment=comment_block)


def render_test_app(expected_factor: int = 2) -> str:
    return APP_TEST_APP_PY_TEMPLATE.format(expected_factor=expected_factor)


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def create_base_fixture_repo(
    repo: Path,
    vepo_bin: Path,
    env: Dict[str, str],
) -> str:
    """Create the deterministic multi-package repo, commit on `main`, and `vepo init`."""
    repo.mkdir(parents=True, exist_ok=True)
    write_text(repo / ".gitignore", "core/dist/\nsdk/dist/\napp/dist/\n__pycache__/\n*.pyc\n")
    write_text(repo / "README.md", "# Synthetic Multi-Package Benchmark Fixture\n\nRevision: 1\n")

    # Package core/: 10 JSON schemas + 10 Python modules = 20 modules + registry + build.py
    write_text(repo / "core" / "src" / "__init__.py", '"""Core package."""\n')
    for i in range(10):
        mod_name = f"mod_{i:02d}"
        schema = {
            "module": mod_name,
            "version": 1,
            "weight": (i + 1) * 13,
            "fields": [f"f_{i}_{j}" for j in range(6)],
        }
        write_text(
            repo / "core" / "schemas" / f"{mod_name}.json",
            json.dumps(schema, sort_keys=True, indent=2) + "\n",
        )
        write_text(
            repo / "core" / "src" / f"{mod_name}.py",
            f'"""Core module {mod_name}."""\n\n'
            f"MODULE_ID = {i}\n"
            f"MODULE_WEIGHT = {(i + 1) * 13}\n\n"
            f"def compute_{mod_name}(x: int) -> int:\n"
            f"    return (x * {i + 3}) ^ {i * 17}\n",
        )
    write_text(
        repo / "core" / "src" / "registry.py",
        '"""Core module registry."""\n\nMODULES = [f"mod_{i:02d}" for i in range(10)]\n',
    )
    write_text(repo / "core" / "build.py", CORE_BUILD_PY)

    # Package sdk/
    write_text(repo / "sdk" / "src" / "__init__.py", '"""SDK package."""\n')
    write_text(repo / "sdk" / "src" / "logic.py", render_sdk_logic(factor=2))
    write_text(repo / "sdk" / "src" / "validators.py", SDK_VALIDATORS_PY)
    write_text(
        repo / "sdk" / "src" / "config.json",
        json.dumps({"sdk_name": "synth-sdk", "strict": True, "retries": 2}, sort_keys=True, indent=2) + "\n",
    )
    write_text(repo / "sdk" / "build.py", SDK_BUILD_PY)

    # Package app/
    write_text(repo / "app" / "__init__.py", '"""App package."""\n')
    write_text(repo / "app" / "handler.py", render_handler("base", salt=0))
    write_text(repo / "app" / "tests" / "__init__.py", "")
    write_text(repo / "app" / "tests" / "test_common.py", APP_TEST_COMMON_PY)
    write_text(repo / "app" / "tests" / "test_app.py", render_test_app(expected_factor=2))

    # Micro-task helper for Scenario 5
    write_text(repo / "tools" / "tiny_step.py", TINY_STEP_SCRIPT)

    # Compute plans
    write_text(
        repo / "compute-plan.json",
        json.dumps(STANDARD_COMPUTE_PLAN, indent=2) + "\n",
    )
    write_text(
        repo / "compute-plan-tiny.json",
        json.dumps(TINY_COMPUTE_PLAN, indent=2) + "\n",
    )

    git_user = ["-c", "user.name=bench", "-c", "user.email=bench@example.org"]
    run_cmd(["git", "init", "-q", "-b", "main"], cwd=repo, env=env)
    run_cmd(["git", "add", "."], cwd=repo, env=env)
    run_cmd(["git", *git_user, "commit", "-qm", "initial synthetic monorepo"], cwd=repo, env=env)
    head_oid = run_cmd(["git", "rev-parse", "HEAD"], cwd=repo, env=env).stdout.decode().strip()

    run_cmd([str(vepo_bin), "init"], cwd=repo, env=env)
    return head_oid


def create_candidate_git_and_vepo(
    repo: Path,
    vepo_bin: Path,
    env: Dict[str, str],
    name: str,
    edits: Dict[str, str],
    *,
    base_ref: str = "main",
) -> str:
    """Create BOTH a Git branch `<name>` and a Vepo Delta `<name>` with identical file edits.

    Returns the Git commit OID of the branch.
    """
    git_user = ["-c", "user.name=bench", "-c", "user.email=bench@example.org"]
    # 1. Create Vepo Delta anchored at base_ref without touching working tree
    run_cmd([str(vepo_bin), "new", name, "--base", base_ref], cwd=repo, env=env)
    for rel_path, content in edits.items():
        run_cmd(
            [str(vepo_bin), "edit", name, rel_path, "--stdin", "-m", f"edit {rel_path}"],
            cwd=repo,
            env=env,
            input_bytes=content.encode("utf-8"),
        )

    # 2. Create matching Git branch via a temporary detached worktree so main stays clean
    with tempfile.TemporaryDirectory(prefix=f"git-mk-{name}-") as wt_tmp:
        wt_path = Path(wt_tmp) / "wt"
        run_cmd(["git", "worktree", "add", "-q", "-B", name, str(wt_path), base_ref], cwd=repo, env=env)
        try:
            for rel_path, content in edits.items():
                write_text(wt_path / rel_path, content)
            run_cmd(["git", "add", "."], cwd=wt_path, env=env)
            run_cmd(
                ["git", *git_user, "commit", "-qm", f"candidate {name}"],
                cwd=wt_path,
                env=env,
            )
            commit_oid = run_cmd(["git", "rev-parse", "HEAD"], cwd=wt_path, env=env).stdout.decode().strip()
        finally:
            run_cmd(["git", "worktree", "remove", "--force", str(wt_path)], cwd=repo, env=env)
    return commit_oid


# ---------------------------------------------------------------------------
# DAG Execution Helpers for Git Baselines & Vepo Compute
# ---------------------------------------------------------------------------

@dataclass
class CandidateRunResult:
    candidate: str
    passed: bool
    task_exit_codes: Dict[str, int] = field(default_factory=dict)
    artifact_hashes: Dict[str, str] = field(default_factory=dict)
    artifact_errors: List[Dict[str, Any]] = field(default_factory=list)
    cache_hits: int = 0
    singleflight_hits: int = 0
    early_cutoffs: int = 0


def run_plan_in_dir(
    workdir: Path,
    plan: Dict[str, Any],
    env: Dict[str, str],
    *,
    skip_tasks: Optional[set] = None,
    collect_hashes: bool = False,
) -> CandidateRunResult:
    """Execute a compute-plan DAG sequentially inside a single Git worktree."""
    skip_tasks = skip_tasks or set()
    exit_codes: Dict[str, int] = {}
    failed_tasks = set()
    passed = True

    for step in plan["steps"]:
        tid = step["name"]
        if any(dep in failed_tasks for dep in step.get("deps", [])):
            exit_codes[tid] = -1
            failed_tasks.add(tid)
            passed = False
            continue
        if tid in skip_tasks:
            exit_codes[tid] = 0
            continue
        p = subprocess.run(
            step["command"],
            cwd=str(workdir),
            env=env,
            capture_output=True,
        )
        exit_codes[tid] = p.returncode
        if p.returncode != 0:
            failed_tasks.add(tid)
            passed = False

    hashes = hash_directory_outputs(workdir, ["core/dist", "sdk/dist"]) if collect_hashes else {}
    return CandidateRunResult(
        candidate=workdir.name,
        passed=passed,
        task_exit_codes=exit_codes,
        artifact_hashes=hashes,
    )


def run_git_worktree_fresh(
    repo: Path,
    candidates: Sequence[str],
    plan: Dict[str, Any],
    jobs: int,
    env: Dict[str, str],
    *,
    keep_worktrees_dir: Optional[Path] = None,
    collect_hashes: bool = False,
) -> Dict[str, Any]:
    """Baseline 1: Fresh detached `git worktree` per candidate, dispatched with ThreadPoolExecutor."""
    wt_root = keep_worktrees_dir if keep_worktrees_dir is not None else Path(tempfile.mkdtemp(prefix="git-wt-fresh-"))
    wt_root.mkdir(parents=True, exist_ok=True)
    results: Dict[str, CandidateRunResult] = {}

    cpu_before = children_cpu_ms()
    t0 = time.perf_counter_ns()

    def _worker(cand: str) -> CandidateRunResult:
        wt_path = wt_root / cand
        run_cmd(["git", "worktree", "add", "-q", "--detach", str(wt_path), cand], cwd=repo, env=env)
        res = run_plan_in_dir(wt_path, plan, env, collect_hashes=collect_hashes)
        res.candidate = cand
        if keep_worktrees_dir is None:
            run_cmd(["git", "worktree", "remove", "--force", str(wt_path)], cwd=repo, env=env)
        return res

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        futs = {pool.submit(_worker, c): c for c in candidates}
        for fut in as_completed(futs):
            res = fut.result()
            results[res.candidate] = res

    wall_ms = (time.perf_counter_ns() - t0) / 1e6
    cpu_ms = children_cpu_ms() - cpu_before

    if keep_worktrees_dir is None:
        shutil.rmtree(wt_root, ignore_errors=True)

    return {
        "wall_ms": round(wall_ms, 3),
        "cpu_ms": round(cpu_ms, 3),
        "results": results,
    }


def run_git_worktree_warm(
    repo: Path,
    candidates: Sequence[str],
    plan: Dict[str, Any],
    jobs: int,
    env: Dict[str, str],
    *,
    collect_hashes: bool = False,
) -> Dict[str, Any]:
    """Baseline 2: Pre-warmed reusable detached `git worktree` pool of size `jobs`."""
    wt_root = Path(tempfile.mkdtemp(prefix="git-wt-warm-"))
    pool_q: "queue.Queue[Path]" = queue.Queue()
    wt_paths: List[Path] = []
    try:
        # Pre-warm pool outside timed window
        for i in range(min(jobs, max(1, len(candidates)))):
            wt_path = wt_root / f"slot-{i}"
            run_cmd(["git", "worktree", "add", "-q", "--detach", str(wt_path), "main"], cwd=repo, env=env)
            wt_paths.append(wt_path)
            pool_q.put(wt_path)

        results: Dict[str, CandidateRunResult] = {}
        cpu_before = children_cpu_ms()
        t0 = time.perf_counter_ns()

        def _worker(cand: str) -> CandidateRunResult:
            wt = pool_q.get()
            try:
                run_cmd(["git", "checkout", "-q", "--force", "--detach", cand], cwd=wt, env=env)
                run_cmd(["git", "clean", "-fdx", "-q"], cwd=wt, env=env)
                res = run_plan_in_dir(wt, plan, env, collect_hashes=collect_hashes)
                res.candidate = cand
                return res
            finally:
                pool_q.put(wt)

        with ThreadPoolExecutor(max_workers=jobs) as pool:
            futs = {pool.submit(_worker, c): c for c in candidates}
            for fut in as_completed(futs):
                res = fut.result()
                results[res.candidate] = res

        wall_ms = (time.perf_counter_ns() - t0) / 1e6
        cpu_ms = children_cpu_ms() - cpu_before
        return {
            "wall_ms": round(wall_ms, 3),
            "cpu_ms": round(cpu_ms, 3),
            "results": results,
        }
    finally:
        for wt in wt_paths:
            run_cmd(["git", "worktree", "remove", "--force", str(wt)], cwd=repo, env=env, check=False)
        shutil.rmtree(wt_root, ignore_errors=True)


def git_path_unchanged(repo: Path, base_ref: str, cand: str, path: str, env: Dict[str, str]) -> bool:
    code = subprocess.run(
        ["git", "diff", "--quiet", base_ref, cand, "--", path], cwd=repo, env=env
    ).returncode
    if code not in (0, 1):
        raise RuntimeError(f"git diff failed for {cand} at {path} (exit={code})")
    return code == 0


def run_git_worktree_manual_cache(
    repo: Path,
    candidates: Sequence[str],
    plan: Dict[str, Any],
    jobs: int,
    env: Dict[str, str],
    cache_dir: Path,
    *,
    base_ref: str = "main",
    collect_hashes: bool = False,
) -> Dict[str, Any]:
    """Baseline 3 ("Strong Git"): Pre-warmed worktree pool + manual single-variant clean-base cache.

    Builds `core/dist` and `sdk/dist` once for `base_ref` if not yet cached, then copies
    them into candidates whose `core/` (and/or `sdk/`) match `base_ref`. Candidates that
    modify `sdk/` or `core/` miss the manual cache and rebuild locally.
    """
    wt_root = Path(tempfile.mkdtemp(prefix="git-wt-mcache-"))
    pool_q: "queue.Queue[Path]" = queue.Queue()
    wt_paths: List[Path] = []
    cache_core = cache_dir / "core_dist"
    cache_sdk = cache_dir / "sdk_dist"

    try:
        for i in range(min(jobs, max(1, len(candidates)))):
            wt_path = wt_root / f"slot-{i}"
            run_cmd(["git", "worktree", "add", "-q", "--detach", str(wt_path), base_ref], cwd=repo, env=env)
            wt_paths.append(wt_path)
            pool_q.put(wt_path)

        results: Dict[str, CandidateRunResult] = {}
        cpu_before = children_cpu_ms()
        t0 = time.perf_counter_ns()

        # Populate single-variant clean-base cache if cold
        if not (cache_core.exists() and cache_sdk.exists()):
            wt = pool_q.get()
            try:
                run_cmd(["git", "checkout", "-q", "--force", "--detach", base_ref], cwd=wt, env=env)
                run_cmd(["git", "clean", "-fdx", "-q"], cwd=wt, env=env)
                run_cmd([sys.executable, "core/build.py"], cwd=wt, env=env)
                run_cmd([sys.executable, "sdk/build.py"], cwd=wt, env=env)
                cache_dir.mkdir(parents=True, exist_ok=True)
                shutil.copytree(wt / "core" / "dist", cache_core, dirs_exist_ok=True)
                shutil.copytree(wt / "sdk" / "dist", cache_sdk, dirs_exist_ok=True)
            finally:
                pool_q.put(wt)

        def _worker(cand: str) -> CandidateRunResult:
            wt = pool_q.get()
            try:
                run_cmd(["git", "checkout", "-q", "--force", "--detach", cand], cwd=wt, env=env)
                run_cmd(["git", "clean", "-fdx", "-q"], cwd=wt, env=env)
                skip = set()
                # Check if core/ matches base_ref
                core_same = git_path_unchanged(repo, base_ref, cand, "core/", env)
                if core_same and cache_core.exists():
                    shutil.copytree(cache_core, wt / "core" / "dist", dirs_exist_ok=True)
                    skip.add("core:build")
                    sdk_same = git_path_unchanged(repo, base_ref, cand, "sdk/", env)
                    if sdk_same and cache_sdk.exists():
                        shutil.copytree(cache_sdk, wt / "sdk" / "dist", dirs_exist_ok=True)
                        skip.add("sdk:build")

                res = run_plan_in_dir(wt, plan, env, skip_tasks=skip, collect_hashes=collect_hashes)
                res.candidate = cand
                res.cache_hits = len(skip)
                return res
            finally:
                pool_q.put(wt)

        with ThreadPoolExecutor(max_workers=jobs) as pool:
            futs = {pool.submit(_worker, c): c for c in candidates}
            for fut in as_completed(futs):
                res = fut.result()
                results[res.candidate] = res

        wall_ms = (time.perf_counter_ns() - t0) / 1e6
        cpu_ms = children_cpu_ms() - cpu_before
        return {
            "wall_ms": round(wall_ms, 3),
            "cpu_ms": round(cpu_ms, 3),
            "results": results,
        }
    finally:
        for wt in wt_paths:
            run_cmd(["git", "worktree", "remove", "--force", str(wt)], cwd=repo, env=env, check=False)
        shutil.rmtree(wt_root, ignore_errors=True)


def collect_vepo_artifact_hashes(repo: Path, digest: str, roots: Sequence[str]) -> Dict[str, str]:
    """Verify the fixture's regular files against their own producing step."""
    if (not isinstance(digest, str) or len(digest) != 64
            or any(c not in "0123456789abcdef" for c in digest)):
        raise ValueError("invalid artifact digest")
    bundle = repo / ".vepo" / "compute" / "artifacts" / digest
    manifest = json.loads((bundle / "manifest.json").read_text(encoding="utf-8"))
    if not isinstance(manifest, dict) or manifest.get("digest") != digest:
        raise ValueError("unexpected manifest identity")
    files = bundle / "files"
    hashes: Dict[str, str] = {}
    for entry in manifest["entries"]:
        path = entry["rel_path"]
        if not isinstance(path, str) or not any(path == r or path.startswith(r + "/") for r in roots):
            raise ValueError(f"unexpected output {path!r}")
        if any(part in ("", ".", "..") for part in path.split("/")):
            raise ValueError(f"invalid artifact path {path!r}")
        target = files / path
        if target.is_symlink() or not target.resolve().is_relative_to(files.resolve()):
            raise ValueError(f"unexpected link {path!r}")
        if entry["kind"] == "dir" and target.is_dir():
            continue
        if entry["kind"] != "file" or path in hashes or not target.is_file():
            raise ValueError(f"unexpected artifact entry {path!r}")
        data = target.read_bytes()
        if entry["size"] != len(data) or entry["executable"] is not False or target.stat().st_mode & 0o111:
            raise ValueError(f"unexpected size or mode for {path!r}")
        hashes[path] = hashlib.sha256(data).hexdigest()
    if not hashes or any(not any(k == r or k.startswith(r + "/") for k in hashes) for r in roots):
        raise ValueError("missing output files")
    return hashes


def parse_batch_report(
    raw: Dict[str, Any],
    candidates: Sequence[str],
    *,
    expected_steps: Sequence[str],
    expected_outputs: Optional[Dict[str, List[str]]] = None,
    repo: Optional[Path] = None,
    collect_hashes: bool = False,
) -> Dict[str, Any]:
    """Accept one complete BatchReport for exactly the requested candidates and plan."""
    def unique_names(names: Sequence[str], kind: str) -> set:
        if (not isinstance(names, (list, tuple, set, frozenset)) or not names
                or any(not isinstance(n, str) or not n.strip() for n in names)
                or len(set(names)) != len(names)):
            raise ValueError(f"Expected nonempty, distinct {kind} names")
        return set(names)

    requested = unique_names(candidates, "candidate")
    planned = unique_names(expected_steps, "step")
    if not isinstance(raw, dict) or not isinstance(raw.get("reports"), dict):
        raise ValueError("Expected a BatchReport with a reports object")
    reports_map = raw["reports"]
    if set(reports_map) != requested:
        raise ValueError("BatchReport candidates differ from the requested set")
    for field in ("total_wall_ms", "total_cpu_ms"):
        if field in raw and (type(raw[field]) is not int or not 0 <= raw[field] < 2**64):
            raise ValueError(f"Invalid BatchReport {field}")

    # Mirror BatchReport aggregation in compute/engine.rs. Skipped dependencies
    # count as failures, but not as executions. Coalesced results can also fail.
    status_counts = {
        "Executed": "executed_count",
        "CacheHit": "cache_hit_count",
        "BatchHit": "cache_hit_count",
        "InflightCoalesced": "coalesced_count",
        "EarlyCutoff": "early_cutoff_count",
        "SkippedFailedDep": None,
    }
    counts = {key: 0 for key in status_counts.values() if key is not None}
    counts["failed_count"] = 0
    parsed_candidates: Dict[str, CandidateRunResult] = {}
    for cname, steps in reports_map.items():
        task_exit_codes: Dict[str, int] = {}
        artifact_hashes: Dict[str, str] = {}
        artifact_errors: List[Dict[str, Any]] = []
        if not isinstance(steps, list) or not steps:
            raise ValueError(f"Expected a nonempty step list for {cname!r}")
        for st in steps:
            if not isinstance(st, dict):
                raise ValueError(f"Invalid step report for {cname!r}")
            tid = st.get("step_name")
            if not isinstance(tid, str) or tid not in planned or tid in task_exit_codes:
                raise ValueError(f"Unexpected or duplicate step {tid!r} for {cname!r}")
            ec = st.get("exit_code")
            status = st.get("status")
            if type(ec) is not int or not -(2**31) <= ec < 2**31:
                raise ValueError(f"Invalid exit_code for {cname!r} step {tid!r}")
            if not isinstance(status, str) or status not in status_counts:
                raise ValueError(f"Invalid status for {cname!r} step {tid!r}")
            if ((status == "SkippedFailedDep" and ec != -1)
                    or (status in ("CacheHit", "BatchHit", "EarlyCutoff") and ec != 0)):
                raise ValueError(f"Inconsistent status and exit_code for {cname!r} step {tid!r}")
            task_exit_codes[tid] = ec
            counter = status_counts[status]
            if counter is not None:
                counts[counter] += 1
            if ec != 0:
                counts["failed_count"] += 1

            digest = st.get("artifact_digest")
            if collect_hashes:
                if repo is None or expected_outputs is None:
                    raise ValueError("repo and expected_outputs are required to check artifacts")
                roots = expected_outputs[tid] if ec == 0 else []
                try:
                    if roots:
                        outputs = collect_vepo_artifact_hashes(repo, digest, roots)
                        if outputs.keys() & artifact_hashes.keys():
                            raise ValueError("overlapping step artifacts")
                        artifact_hashes.update(outputs)
                    elif digest is not None:
                        raise ValueError("unexpected artifact for a step without outputs")
                except (OSError, ValueError, KeyError, TypeError) as exc:
                    artifact_errors.append(
                        {"candidate": str(cname), "step": tid, "artifact_digest": digest, "error": str(exc)}
                    )

        if set(task_exit_codes) != planned:
            raise ValueError(f"Missing plan steps for {cname!r}: {sorted(planned - task_exit_codes.keys())}")
        parsed_candidates[cname] = CandidateRunResult(
            candidate=cname,
            passed=all(ec == 0 for ec in task_exit_codes.values()),
            task_exit_codes=task_exit_codes,
            artifact_hashes=artifact_hashes,
            artifact_errors=artifact_errors,
        )

    for key, actual in counts.items():
        if type(raw.get(key)) is not int or raw[key] != actual:
            raise ValueError(f"Inconsistent BatchReport {key}: expected {actual}, got {raw.get(key)!r}")

    return {
        "reported_wall_ms": raw.get("total_wall_ms"),
        "reported_cpu_ms": raw.get("total_cpu_ms"),
        "cache_hits": counts["cache_hit_count"],
        "singleflight_hits": counts["coalesced_count"],
        "early_cutoffs": counts["early_cutoff_count"],
        "redundant_avoided": counts["cache_hit_count"] + counts["coalesced_count"] + counts["early_cutoff_count"],
        "tasks_executed": counts["executed_count"],
        "results": parsed_candidates,
        "raw_keys": sorted(raw.keys()),
    }


def verify_equivalence(
    git_results: Dict[str, CandidateRunResult],
    vepo_results: Dict[str, CandidateRunResult],
    candidates: Sequence[str],
) -> Dict[str, Any]:
    """Compare verdicts, task exit codes, and complete `{rel_path: sha256}` output maps between Git and Vepo."""
    mismatches: List[Dict[str, Any]] = []
    total_file_comparisons = 0

    for c in candidates:
        g = git_results.get(c)
        v = vepo_results.get(c)
        if g is None:
            mismatches.append({"candidate": c, "error": "missing in git results"})
            continue
        if v is None:
            mismatches.append({"candidate": c, "error": "missing in vepo report"})
            continue
        if v.artifact_errors:
            mismatches.extend(v.artifact_errors)
        if g.passed != v.passed:
            mismatches.append({"candidate": c, "git_passed": g.passed, "vepo_passed": v.passed})

        all_tasks = sorted(set(g.task_exit_codes.keys()) | set(v.task_exit_codes.keys()))
        for tid in all_tasks:
            if tid not in g.task_exit_codes:
                mismatches.append({"candidate": c, "task": tid, "error": "extra_task_in_vepo", "vepo_exit": v.task_exit_codes[tid]})
            elif tid not in v.task_exit_codes:
                mismatches.append({"candidate": c, "task": tid, "error": "missing_task_in_vepo", "git_exit": g.task_exit_codes[tid]})
            elif g.task_exit_codes[tid] != v.task_exit_codes[tid]:
                mismatches.append(
                    {"candidate": c, "task": tid, "git_exit": g.task_exit_codes[tid], "vepo_exit": v.task_exit_codes[tid]}
                )

        all_paths = sorted(set(g.artifact_hashes.keys()) | set(v.artifact_hashes.keys()))
        for apath in all_paths:
            total_file_comparisons += 1
            if apath not in g.artifact_hashes:
                mismatches.append(
                    {"candidate": c, "artifact": apath, "error": "extra_in_vepo", "vepo_hash": v.artifact_hashes[apath]}
                )
            elif apath not in v.artifact_hashes:
                mismatches.append(
                    {"candidate": c, "artifact": apath, "error": "missing_in_vepo", "git_hash": g.artifact_hashes[apath]}
                )
            elif g.artifact_hashes[apath] != v.artifact_hashes[apath]:
                mismatches.append(
                    {
                        "candidate": c,
                        "artifact": apath,
                        "git_hash": g.artifact_hashes[apath],
                        "vepo_hash": v.artifact_hashes[apath],
                    }
                )

    if total_file_comparisons == 0:
        mismatches.append({"error": "zero_artifact_files_compared"})

    return {
        "candidates_checked": len(candidates),
        "artifact_files_compared": total_file_comparisons,
        "all_verdicts_and_hashes_match": len(mismatches) == 0 and total_file_comparisons > 0,
        "mismatches": mismatches,
    }


def run_vepo_compute_batch(
    repo: Path,
    vepo_bin: Path,
    candidates: Sequence[str],
    plan_file: str,
    jobs: int,
    env: Dict[str, str],
    *,
    collect_hashes: bool = False,
) -> Dict[str, Any]:
    """Invoke `vepo compute batch <cands...> --plan <plan_file> --jobs <J> --json`."""
    def unique_object(pairs: List[Tuple[str, Any]]) -> Dict[str, Any]:
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError("Duplicate JSON object key")
        return result

    def invalid_constant(token: str) -> None:
        raise ValueError(f"Invalid JSON constant {token}")

    plan = json.loads((repo / plan_file).read_text(encoding="utf-8"),
                      object_pairs_hook=unique_object, parse_constant=invalid_constant)
    if not isinstance(plan, dict) or not isinstance(plan.get("steps"), list):
        raise ValueError(f"Invalid compute plan {plan_file!r}")
    expected_steps = [step.get("name") if isinstance(step, dict) else None for step in plan["steps"]]
    cmd = [
        str(vepo_bin),
        "compute",
        "batch",
        *candidates,
        "--plan",
        plan_file,
        "--jobs",
        str(jobs),
        "--json",
    ]
    cpu_before = children_cpu_ms()
    t0 = time.perf_counter_ns()
    p = subprocess.run(cmd, cwd=str(repo), env=env, capture_output=True)
    wall_ms = (time.perf_counter_ns() - t0) / 1e6
    cpu_ms = children_cpu_ms() - cpu_before

    # --json returns zero even for failed actions. A nonzero process exit
    # means the invocation itself failed, regardless of anything on stdout.
    stderr_text = p.stderr.decode("utf-8", errors="replace").strip()
    if p.returncode != 0:
        raise RuntimeError(f"vepo compute batch failed (exit={p.returncode}): stderr={stderr_text[:400]!r}")
    try:
        raw = json.loads(p.stdout.decode("utf-8"), object_pairs_hook=unique_object, parse_constant=invalid_constant)
    except ValueError as exc:
        raise RuntimeError(
            f"vepo compute batch failed to return valid JSON: stderr={stderr_text[:400]!r} stdout={p.stdout[:400]!r}"
        ) from exc
    parsed = parse_batch_report(
        raw, candidates, expected_steps=expected_steps, repo=repo, collect_hashes=collect_hashes,
        expected_outputs={step["name"]: step.get("outputs", []) for step in plan["steps"]},
    )
    if collect_hashes:
        # The Git workers also hash outputs before stopping their wall timers.
        wall_ms = (time.perf_counter_ns() - t0) / 1e6
    parsed.pop("raw_keys")
    return {
        "wall_ms": round(wall_ms, 3),
        "cpu_ms": round(cpu_ms, 3),
        "exit_code": p.returncode,
        **parsed,
    }


def wipe_vepo_compute_cache(repo: Path) -> None:
    cache_dir = repo / ".vepo" / "compute"
    if cache_dir.exists():
        shutil.rmtree(cache_dir)


def check_vepo_compute_available(vepo_bin: Path, env: Dict[str, str]) -> Tuple[bool, str]:
    p = subprocess.run([str(vepo_bin), "compute", "--help"], capture_output=True, text=True, env=env)
    if p.returncode == 0:
        return True, ""
    return False, (p.stderr or p.stdout).strip()


# ---------------------------------------------------------------------------
# Scenario 1: Launch Overhead Diagnostic (Git worktree vs Vepo run --no-capture)
# ---------------------------------------------------------------------------

def run_scenario_1_launch_overhead(
    repo: Path,
    vepo_bin: Path,
    env: Dict[str, str],
    iters: int,
) -> Dict[str, Any]:
    """Mirror Results.md launch microbenchmarks: Git worktree vs `vepo run --no-capture`."""
    print(f"[Scenario 1] Launch Overhead Diagnostic ({iters} iterations each)...", flush=True)
    probes = [
        ("true", ["/usr/bin/true"]),
        ("python3_S_pass", [sys.executable, "-S", "-c", "pass"]),
        ("python3_pass", [sys.executable, "-c", "pass"]),
        (
            "python3_stdlib_imports",
            [sys.executable, "-c", "import unittest, json, pathlib, subprocess"],
        ),
    ]

    delta_name = "launch-probe"
    run_cmd([str(vepo_bin), "new", delta_name, "--base", "main"], cwd=repo, env=env)

    wt_dir = Path(tempfile.mkdtemp(prefix="git-wt-launch-"))
    wt_path = wt_dir / "wt"
    run_cmd(["git", "worktree", "add", "-q", "--detach", str(wt_path), "main"], cwd=repo, env=env)

    report: Dict[str, Any] = {"iterations": iters, "warmup": 3, "probes": {}}
    try:
        for label, cmd in probes:
            git_samples: List[float] = []
            vepo_samples: List[float] = []
            vepo_cmd = [str(vepo_bin), "run", "--no-capture", delta_name, "--", *cmd]

            for i in range(iters + 3):
                # Alternate order each iteration to cancel thermal/scheduler drift
                order = ("git", "vepo") if (i % 2 == 0) else ("vepo", "git")
                for mode in order:
                    t0 = time.perf_counter_ns()
                    if mode == "git":
                        subprocess.run(cmd, cwd=str(wt_path), env=env, capture_output=True, check=True)
                    else:
                        subprocess.run(vepo_cmd, cwd=str(repo), env=env, capture_output=True, check=True)
                    elapsed_ms = (time.perf_counter_ns() - t0) / 1e6
                    if i >= 3:
                        if mode == "git":
                            git_samples.append(elapsed_ms)
                        else:
                            vepo_samples.append(elapsed_ms)

            git_stat = summarize_ms(git_samples)
            vepo_stat = summarize_ms(vepo_samples)
            overhead_ms = round(vepo_stat["median_ms"] - git_stat["median_ms"], 3)
            ratio = round(vepo_stat["median_ms"] / git_stat["median_ms"], 3) if git_stat["median_ms"] > 0 else 0.0
            report["probes"][label] = {
                "command": " ".join(cmd),
                "git_worktree": git_stat,
                "vepo_run_no_capture": vepo_stat,
                "overhead_ms": overhead_ms,
                "ratio": ratio,
            }
            print(
                f"  {label:24s} git={git_stat['median_ms']:6.2f}ms  "
                f"vepo={vepo_stat['median_ms']:6.2f}ms  "
                f"overhead=+{overhead_ms:6.2f}ms ({ratio:.2f}x)",
                flush=True,
            )
    finally:
        run_cmd(["git", "worktree", "remove", "--force", str(wt_path)], cwd=repo, env=env, check=False)
        shutil.rmtree(wt_dir, ignore_errors=True)
    return report


# ---------------------------------------------------------------------------
# Scenario 2: 10 Competing Implementations (Cold vs Warm, Scaling K)
# ---------------------------------------------------------------------------

COMPETING_FAILURES = {"cand-09": "wrong_result", "cand-10": "exception"}


def setup_competing_candidates(repo: Path, vepo_bin: Path, env: Dict[str, str]) -> Tuple[List[str], Dict[str, bool]]:
    """Create cand-01..cand-10 (cand-09 & cand-10 intentionally fail tests) + cand-marginal."""
    cands: List[str] = []
    expected_pass: Dict[str, bool] = {}
    for i in range(1, 11):
        name = f"cand-{i:02d}"
        fail_mode = COMPETING_FAILURES.get(name)
        edits = {"app/handler.py": render_handler(name, salt=i * 11, fail_mode=fail_mode)}
        create_candidate_git_and_vepo(repo, vepo_bin, env, name, edits, base_ref="main")
        cands.append(name)
        expected_pass[name] = fail_mode is None

    # Extra K+1th candidate for warm marginal cost test
    create_candidate_git_and_vepo(
        repo,
        vepo_bin,
        env,
        "cand-marginal",
        {"app/handler.py": render_handler("cand-marginal", salt=999)},
        base_ref="main",
    )
    expected_pass["cand-marginal"] = True
    return cands, expected_pass


def verify_runs(
    candidates: Sequence[str],
    plan: Dict[str, Any],
    *,
    expected_pass: Optional[Dict[str, bool]] = None,
    **arms: Dict[str, Any],
) -> None:
    """Require the fixture's exact outcomes, even if all arms agree on a wrong result."""
    for arm, run in arms.items():
        results = run["results"]
        if set(results) != set(candidates) or len(results) != len(candidates):
            raise ValueError(f"{arm}: expected candidates {list(candidates)}, got {list(results)}")
        for name in candidates:
            result = results[name]
            passed = expected_pass[name] if expected_pass is not None else name not in COMPETING_FAILURES
            exits = {step["name"]: 0 for step in plan["steps"]}
            if not passed:
                exits["app:test_app"] = 1
            if (
                result.candidate != name
                or result.passed is not passed
                or result.task_exit_codes != exits
                or any(type(code) is not int for code in result.task_exit_codes.values())
                or result.artifact_errors
            ):
                raise ValueError(
                    f"{arm} {name}: expected passed={passed}, exits={exits}, got {result}"
                )


def run_scenario_2_competing(
    repo: Path,
    vepo_bin: Path,
    env: Dict[str, str],
    all_cands: Sequence[str],
    expected_pass: Dict[str, bool],
    k_values: Sequence[int],
    default_jobs: int,
    repeats: int,
) -> Dict[str, Any]:
    print(f"[Scenario 2] Competing Implementations (K={list(k_values)}, J={default_jobs}, repeats={repeats})...", flush=True)
    out: Dict[str, Any] = {"jobs": default_jobs, "repeats": repeats, "by_k": {}}

    for k in k_values:
        subset = list(all_cands[:k])
        fresh_wall, fresh_cpu = [], []
        warm_wall, warm_cpu = [], []
        mcache_cold_wall, mcache_cold_cpu = [], []
        mcache_warm_wall, mcache_warm_cpu = [], []
        vepo_cold_wall, vepo_cold_cpu, vepo_cold_rep_cpu = [], [], []
        vepo_cold_sf, vepo_cold_cache = [], []
        vepo_warm_reverify_wall, vepo_warm_reverify_cpu = [], []
        vepo_marginal_wall, vepo_marginal_cpu, vepo_marginal_hits = [], [], []
        for _ in range(repeats):
            # 1. git-worktree-fresh
            res_fresh = run_git_worktree_fresh(repo, subset, STANDARD_COMPUTE_PLAN, default_jobs, env)
            fresh_wall.append(res_fresh["wall_ms"])
            fresh_cpu.append(res_fresh["cpu_ms"])

            # 2. git-worktree-warm
            res_warm = run_git_worktree_warm(repo, subset, STANDARD_COMPUTE_PLAN, default_jobs, env)
            warm_wall.append(res_warm["wall_ms"])
            warm_cpu.append(res_warm["cpu_ms"])

            # 3. git-worktree-manual-cache (cold then warm)
            with tempfile.TemporaryDirectory(prefix="git-mcache-") as mc_tmp:
                mc_dir = Path(mc_tmp)
                res_mc_cold = run_git_worktree_manual_cache(
                    repo, subset, STANDARD_COMPUTE_PLAN, default_jobs, env, mc_dir
                )
                mcache_cold_wall.append(res_mc_cold["wall_ms"])
                mcache_cold_cpu.append(res_mc_cold["cpu_ms"])

                res_mc_warm = run_git_worktree_manual_cache(
                    repo, ["cand-marginal"], STANDARD_COMPUTE_PLAN, 1, env, mc_dir
                )
                mcache_warm_wall.append(res_mc_warm["wall_ms"])
                mcache_warm_cpu.append(res_mc_warm["cpu_ms"])

            # 4. vepo-compute-batch: Cold -> Warm Re-verify -> Warm Marginal (K+1th)
            wipe_vepo_compute_cache(repo)
            res_vcold = run_vepo_compute_batch(
                repo, vepo_bin, subset, "compute-plan.json", default_jobs, env
            )
            vepo_cold_wall.append(res_vcold["wall_ms"])
            vepo_cold_cpu.append(res_vcold["cpu_ms"])
            if res_vcold["reported_cpu_ms"] is not None:
                vepo_cold_rep_cpu.append(res_vcold["reported_cpu_ms"])
            vepo_cold_sf.append(res_vcold["singleflight_hits"])
            vepo_cold_cache.append(res_vcold["cache_hits"])

            # Warm re-verify same K candidates
            res_vwarm = run_vepo_compute_batch(
                repo, vepo_bin, subset, "compute-plan.json", default_jobs, env
            )
            vepo_warm_reverify_wall.append(res_vwarm["wall_ms"])
            vepo_warm_reverify_cpu.append(res_vwarm["cpu_ms"])

            # Warm marginal: add K+1th candidate on warm cache
            res_vmarg = run_vepo_compute_batch(
                repo, vepo_bin, ["cand-marginal"], "compute-plan.json", 1, env
            )
            vepo_marginal_wall.append(res_vmarg["wall_ms"])
            vepo_marginal_cpu.append(res_vmarg["cpu_ms"])
            vepo_marginal_hits.append(res_vmarg["cache_hits"])

            verify_runs(
                subset, STANDARD_COMPUTE_PLAN, expected_pass=expected_pass,
                git_fresh=res_fresh, git_warm=res_warm, git_manual=res_mc_cold,
                vepo_cold=res_vcold, vepo_warm=res_vwarm,
            )
            verify_runs(
                ["cand-marginal"], STANDARD_COMPUTE_PLAN, expected_pass=expected_pass,
                git_marginal=res_mc_warm, vepo_marginal=res_vmarg,
            )

        correctness_check = {"checked": len(subset), "all_match": True, "mismatches": []}

        gw_med = statistics.median(warm_wall)
        vc_med = statistics.median(vepo_cold_wall)
        speedup_vs_git_warm = round(gw_med / vc_med, 2) if vc_med > 0 else 0.0
        speedup_vs_git_fresh = round(statistics.median(fresh_wall) / vc_med, 2) if vc_med > 0 else 0.0
        cpu_speedup_vs_git_warm = (
            round(statistics.median(warm_cpu) / statistics.median(vepo_cold_cpu), 2)
            if statistics.median(vepo_cold_cpu) > 0
            else 0.0
        )

        out["by_k"][str(k)] = {
            "k": k,
            "git_worktree_fresh": {"wall": summarize_ms(fresh_wall), "cpu": summarize_ms(fresh_cpu)},
            "git_worktree_warm": {"wall": summarize_ms(warm_wall), "cpu": summarize_ms(warm_cpu)},
            "git_worktree_manual_cache_cold": {
                "wall": summarize_ms(mcache_cold_wall),
                "cpu": summarize_ms(mcache_cold_cpu),
            },
            "git_worktree_manual_cache_marginal": {
                "wall": summarize_ms(mcache_warm_wall),
                "cpu": summarize_ms(mcache_warm_cpu),
            },
            "vepo_compute_cold": {
                "wall": summarize_ms(vepo_cold_wall),
                "cpu": summarize_ms(vepo_cold_cpu),
                "reported_cpu": summarize_ms(vepo_cold_rep_cpu) if vepo_cold_rep_cpu else None,
                "median_singleflight_hits": int(statistics.median(vepo_cold_sf)),
                "median_cache_hits": int(statistics.median(vepo_cold_cache)),
            },
            "vepo_compute_warm_reverify": {
                "wall": summarize_ms(vepo_warm_reverify_wall),
                "cpu": summarize_ms(vepo_warm_reverify_cpu),
            },
            "vepo_compute_warm_marginal": {
                "wall": summarize_ms(vepo_marginal_wall),
                "cpu": summarize_ms(vepo_marginal_cpu),
                "median_cache_hits": int(statistics.median(vepo_marginal_hits)),
            },
            "speedup_cold_vs_git_warm": speedup_vs_git_warm,
            "speedup_cold_vs_git_fresh": speedup_vs_git_fresh,
            "cpu_speedup_cold_vs_git_warm": cpu_speedup_vs_git_warm,
            "correctness": correctness_check,
        }
        print(
            f"  K={k:2d}: git-warm={gw_med:7.1f}ms  vepo-cold={vc_med:7.1f}ms ({speedup_vs_git_warm:.2f}x)  "
            f"vepo-warm-reverify={statistics.median(vepo_warm_reverify_wall):6.1f}ms  "
            f"vepo-marginal={statistics.median(vepo_marginal_wall):6.1f}ms  "
            f"correct={correctness_check['all_match']}",
            flush=True,
        )
    return out


# ---------------------------------------------------------------------------
# Scenario 3: Concurrency Scaling (J = 1, 2, 4, 8 on K = 10 candidates)
# ---------------------------------------------------------------------------

def run_scenario_3_concurrency(
    repo: Path,
    vepo_bin: Path,
    env: Dict[str, str],
    all_cands: Sequence[str],
    job_values: Sequence[int],
    repeats: int,
) -> Dict[str, Any]:
    k = len(all_cands)
    logical_tasks = k * len(STANDARD_COMPUTE_PLAN["steps"])
    print(f"[Scenario 3] Concurrency Scaling (K={k}, J={list(job_values)}, repeats={repeats})...", flush=True)
    out: Dict[str, Any] = {"k": k, "logical_tasks": logical_tasks, "repeats": repeats, "by_jobs": {}}

    for j in job_values:
        gw_wall, gw_cpu = [], []
        mc_wall, mc_cpu = [], []
        vc_wall, vc_cpu, vc_rep_cpu, vc_avoided = [], [], [], []

        for _ in range(repeats):
            res_gw = run_git_worktree_warm(repo, all_cands, STANDARD_COMPUTE_PLAN, j, env)
            gw_wall.append(res_gw["wall_ms"])
            gw_cpu.append(res_gw["cpu_ms"])

            with tempfile.TemporaryDirectory(prefix="git-mcache-s3-") as mc_tmp:
                res_mc = run_git_worktree_manual_cache(
                    repo, all_cands, STANDARD_COMPUTE_PLAN, j, env, Path(mc_tmp)
                )
                mc_wall.append(res_mc["wall_ms"])
                mc_cpu.append(res_mc["cpu_ms"])

            wipe_vepo_compute_cache(repo)
            res_vc = run_vepo_compute_batch(repo, vepo_bin, all_cands, "compute-plan.json", j, env)
            vc_wall.append(res_vc["wall_ms"])
            vc_cpu.append(res_vc["cpu_ms"])
            if res_vc["reported_cpu_ms"] is not None:
                vc_rep_cpu.append(res_vc["reported_cpu_ms"])
            vc_avoided.append(res_vc["redundant_avoided"])
            verify_runs(
                all_cands, STANDARD_COMPUTE_PLAN, git_warm=res_gw, git_manual=res_mc, vepo_cold=res_vc
            )

        gw_med = statistics.median(gw_wall)
        vc_med = statistics.median(vc_wall)
        wall_speedup = round(gw_med / vc_med, 2) if vc_med > 0 else 0.0
        cpu_speedup = (
            round(statistics.median(gw_cpu) / statistics.median(vc_cpu), 2)
            if statistics.median(vc_cpu) > 0
            else 0.0
        )
        out["by_jobs"][str(j)] = {
            "jobs": j,
            "git_worktree_warm": {"wall": summarize_ms(gw_wall), "cpu": summarize_ms(gw_cpu)},
            "git_worktree_manual_cache": {"wall": summarize_ms(mc_wall), "cpu": summarize_ms(mc_cpu)},
            "vepo_compute_cold": {
                "wall": summarize_ms(vc_wall),
                "cpu": summarize_ms(vc_cpu),
                "reported_cpu": summarize_ms(vc_rep_cpu) if vc_rep_cpu else None,
                "median_redundant_avoided": int(statistics.median(vc_avoided)),
            },
            "wall_speedup_vs_git_warm": wall_speedup,
            "cpu_speedup_vs_git_warm": cpu_speedup,
        }
        print(
            f"  J={j:2d}: git-warm={gw_med:7.1f}ms  vepo-cold={vc_med:7.1f}ms ({wall_speedup:.2f}x wall, "
            f"{cpu_speedup:.2f}x CPU, avoided={int(statistics.median(vc_avoided))}/{logical_tasks})",
            flush=True,
        )
    return out


# ---------------------------------------------------------------------------
# Scenario 4: Divergent Revisions, Multi-Variant Builds & Early Cutoff
# ---------------------------------------------------------------------------

def run_scenario_4_divergent(
    repo: Path,
    vepo_bin: Path,
    env: Dict[str, str],
    jobs: int,
    repeats: int,
) -> Dict[str, Any]:
    print(f"[Scenario 4] Divergent Revisions, Multi-Variant & Early Cutoff (J={jobs}, repeats={repeats})...", flush=True)
    # 4 candidates on clean sdk/ (Variant A)
    variant_a = []
    for i in range(1, 5):
        name = f"div-a{i}"
        create_candidate_git_and_vepo(
            repo, vepo_bin, env, name,
            {"app/handler.py": render_handler(name, salt=100 + i)},
            base_ref="main",
        )
        variant_a.append(name)

    # 3 candidates modifying sdk/src/logic.py semantically (Variant B: factor=3)
    variant_b = []
    sdk_v_b = render_sdk_logic(factor=3, extra_comment="Variant B semantic factor change")
    test_v_b = render_test_app(expected_factor=3)
    for i in range(1, 4):
        name = f"div-b{i}"
        create_candidate_git_and_vepo(
            repo, vepo_bin, env, name,
            {
                "sdk/src/logic.py": sdk_v_b,
                "app/handler.py": render_handler(name, salt=200 + i),
                "app/tests/test_app.py": test_v_b,
            },
            base_ref="main",
        )
        variant_b.append(name)

    # 3 candidates adding a comment-only edit to sdk/src/logic.py (Early Cutoff!)
    # div-c1 & div-c2 share app/handler.py with div-a1 -> both test_common & test_app hit Early Cutoff!
    # div-c3 has unique app/handler.py -> test_common hits Early Cutoff, test_app runs!
    variant_c = []
    for i in range(1, 4):
        name = f"div-c{i}"
        edits = {
            "sdk/src/logic.py": render_sdk_logic(factor=2, extra_comment=f"Docstring/comment edit #{i} only"),
            "app/handler.py": render_handler("div-a1" if i <= 2 else name, salt=101 if i <= 2 else 300 + i),
        }
        create_candidate_git_and_vepo(repo, vepo_bin, env, name, edits, base_ref="main")
        variant_c.append(name)

    # Advance Git HEAD on main touching ONLY README.md, then create a rebased candidate `div-rebased`
    git_user = ["-c", "user.name=bench", "-c", "user.email=bench@example.org"]
    write_text(repo / "README.md", "# Synthetic Multi-Package Benchmark Fixture\n\nRevision: 2 (docs only)\n")
    run_cmd(["git", "add", "README.md"], cwd=repo, env=env)
    run_cmd(["git", *git_user, "commit", "-qm", "docs: update README"], cwd=repo, env=env)
    rebased_name = "div-rebased"
    create_candidate_git_and_vepo(
        repo, vepo_bin, env, rebased_name,
        {"app/handler.py": render_handler("div-a1", salt=101)},
        base_ref="main",
    )

    all_div = variant_a + variant_b + variant_c + [rebased_name]
    gw_wall, gw_cpu = [], []
    mc_wall, mc_cpu = [], []
    vc_wall, vc_cpu, vc_ec, vc_hits, vc_sf = [], [], [], [], []
    rebased_warm_wall, rebased_warm_hits = [], []
    equivalence: Dict[str, Any] = {}

    for _ in range(repeats):
        res_gw = run_git_worktree_warm(
            repo, all_div, STANDARD_COMPUTE_PLAN, jobs, env, collect_hashes=True
        )
        gw_wall.append(res_gw["wall_ms"])
        gw_cpu.append(res_gw["cpu_ms"])

        with tempfile.TemporaryDirectory(prefix="git-mcache-s4-") as mc_tmp:
            res_mc = run_git_worktree_manual_cache(
                repo, all_div, STANDARD_COMPUTE_PLAN, jobs, env, Path(mc_tmp), base_ref="main", collect_hashes=True
            )
            mc_wall.append(res_mc["wall_ms"])
            mc_cpu.append(res_mc["cpu_ms"])

        # Cold batch across all 10 divergent candidates (Variant A + B + Early Cutoff)
        wipe_vepo_compute_cache(repo)
        res_vc = run_vepo_compute_batch(
            repo,
            vepo_bin,
            variant_a + variant_b + variant_c,
            "compute-plan.json",
            jobs,
            env,
            collect_hashes=True,
        )
        # Then verify the rebased candidate (different base_oid, identical task inputs -> should hit cache!)
        res_rebased = run_vepo_compute_batch(
            repo,
            vepo_bin,
            [rebased_name],
            "compute-plan.json",
            1,
            env,
            collect_hashes=True,
        )
        vc_wall.append(res_vc["wall_ms"] + res_rebased["wall_ms"])
        vc_cpu.append(res_vc["cpu_ms"] + res_rebased["cpu_ms"])
        vc_ec.append(res_vc["early_cutoffs"])
        vc_hits.append(res_vc["cache_hits"] + res_rebased["cache_hits"])
        vc_sf.append(res_vc["singleflight_hits"])
        rebased_warm_wall.append(res_rebased["wall_ms"])
        rebased_warm_hits.append(res_rebased["cache_hits"])

        verify_runs(all_div, STANDARD_COMPUTE_PLAN, git_warm=res_gw, git_manual=res_mc)
        verify_runs(variant_a + variant_b + variant_c, STANDARD_COMPUTE_PLAN, vepo_cold=res_vc)
        verify_runs([rebased_name], STANDARD_COMPUTE_PLAN, vepo_rebased=res_rebased)

        git_results = res_gw["results"]
        expected_files = {
            "core/dist/bundle.json", "core/dist/generated_core.py", "core/dist/manifest.json",
            "sdk/dist/sdk_bundle.json", "sdk/dist/sdk_compiled.py",
        }
        for name in all_div:
            hashes = git_results[name].artifact_hashes
            if set(hashes) != expected_files or hashes != res_mc["results"][name].artifact_hashes:
                raise ValueError(f"Scenario 4: missing or inconsistent Git outputs for {name}")

        sdk = "sdk/dist/sdk_compiled.py"
        baseline = git_results["div-a1"].artifact_hashes[sdk]
        for name in all_div:
            changed = git_results[name].artifact_hashes[sdk] != baseline
            if changed != (name in variant_b):
                raise ValueError(f"Scenario 4: unexpected SDK output for {name}")

        vepo_results = {**res_vc["results"], **res_rebased["results"]}
        eq = verify_equivalence(git_results, vepo_results, all_div)
        if not eq["all_verdicts_and_hashes_match"]:
            raise ValueError(f"Scenario 4 equivalence failed: {eq['mismatches']}")
        equivalence = {
            **eq,
            "early_cutoff_sdk_bytes_identical": True,
            "variant_b_sdk_bytes_distinct": True,
        }

    gw_med = statistics.median(gw_wall)
    mc_med = statistics.median(mc_wall)
    vc_med = statistics.median(vc_wall)
    print(
        f"  git-warm={gw_med:7.1f}ms  git-manual-cache={mc_med:7.1f}ms  vepo={vc_med:7.1f}ms "
        f"({gw_med / vc_med if vc_med else 0:.2f}x vs git-warm, {mc_med / vc_med if vc_med else 0:.2f}x vs manual-cache)  "
        f"rebased={statistics.median(rebased_warm_wall):.1f}ms  "
        f"equiv={equivalence['all_verdicts_and_hashes_match']} ({equivalence['artifact_files_compared']} files)",
        flush=True,
    )
    return {
        "jobs": jobs,
        "repeats": repeats,
        "groups": {
            "variant_a_clean_sdk": variant_a,
            "variant_b_semantic_sdk": variant_b,
            "variant_c_early_cutoff": variant_c,
            "rebased_readme_only": rebased_name,
        },
        "git_worktree_warm": {"wall": summarize_ms(gw_wall), "cpu": summarize_ms(gw_cpu)},
        "git_worktree_manual_cache": {"wall": summarize_ms(mc_wall), "cpu": summarize_ms(mc_cpu)},
        "vepo_compute": {
            "wall": summarize_ms(vc_wall),
            "cpu": summarize_ms(vc_cpu),
            "median_early_cutoffs": int(statistics.median(vc_ec)),
            "median_cache_hits": int(statistics.median(vc_hits)),
            "median_singleflight_hits": int(statistics.median(vc_sf)),
            "rebased_candidate_wall": summarize_ms(rebased_warm_wall),
            "rebased_candidate_median_cache_hits": int(statistics.median(rebased_warm_hits)),
        },
        "speedup_vs_git_warm": round(gw_med / vc_med, 2) if vc_med > 0 else 0.0,
        "speedup_vs_git_manual_cache": round(mc_med / vc_med, 2) if vc_med > 0 else 0.0,
        "equivalence": equivalence,
    }


# ---------------------------------------------------------------------------
# Scenario 5: Architecture Limits (Zero-Sharing Tiny Tasks) & Storage Overhead
# ---------------------------------------------------------------------------

def run_scenario_5_limits_and_storage(
    repo: Path,
    vepo_bin: Path,
    env: Dict[str, str],
    competing_cands: Sequence[str],
    jobs: int,
    repeats: int,
) -> Dict[str, Any]:
    print(f"[Scenario 5] Limits Probe (0% sharing, ~5ms tasks) & Storage Overhead...", flush=True)

    # 1. Measure storage overhead FIRST while .vepo/compute/ holds Scenario 4's multi-variant cache
    vepo_storage_after_s4 = dir_disk_usage(repo / ".vepo" / "compute")

    # Compare against 10 simultaneous built Git worktrees
    wt_storage_dir = Path(tempfile.mkdtemp(prefix="git-wt-storage-"))
    try:
        storage_run = run_git_worktree_fresh(
            repo,
            competing_cands,
            STANDARD_COMPUTE_PLAN,
            jobs,
            env,
            keep_worktrees_dir=wt_storage_dir,
        )
        verify_runs(competing_cands, STANDARD_COMPUTE_PLAN, git_storage=storage_run)
        git_worktrees_storage = dir_disk_usage(wt_storage_dir)
    finally:
        for c in competing_cands:
            wt = wt_storage_dir / c
            if wt.exists():
                run_cmd(["git", "worktree", "remove", "--force", str(wt)], cwd=repo, env=env, check=False)
        shutil.rmtree(wt_storage_dir, ignore_errors=True)

    # 2. All-unique / zero-sharing workload with tiny ~5ms tasks
    uniq_cands = []
    for i in range(1, 11):
        name = f"uniq-{i:02d}"
        edits = {
            "core/src/mod_00.py": f'"""Unique core {i}."""\nMODULE_ID = 0\nUNIQUE_CORE = {i}\n',
            "sdk/src/logic.py": render_sdk_logic(factor=2 + i, extra_comment=f"unique sdk {i}"),
            "app/handler.py": render_handler(name, salt=500 + i),
        }
        create_candidate_git_and_vepo(repo, vepo_bin, env, name, edits, base_ref="main")
        uniq_cands.append(name)

    gw_wall, gw_cpu = [], []
    vc_wall, vc_cpu = [], []
    for _ in range(repeats):
        res_gw = run_git_worktree_warm(repo, uniq_cands, TINY_COMPUTE_PLAN, jobs, env)
        gw_wall.append(res_gw["wall_ms"])
        gw_cpu.append(res_gw["cpu_ms"])

        wipe_vepo_compute_cache(repo)
        res_vc = run_vepo_compute_batch(repo, vepo_bin, uniq_cands, "compute-plan-tiny.json", jobs, env)
        verify_runs(uniq_cands, TINY_COMPUTE_PLAN, git_warm=res_gw, vepo_cold=res_vc)
        vc_wall.append(res_vc["wall_ms"])
        vc_cpu.append(res_vc["cpu_ms"])

    gw_med = statistics.median(gw_wall)
    vc_med = statistics.median(vc_wall)
    overhead_ratio = round(vc_med / gw_med, 2) if gw_med > 0 else 0.0
    print(
        f"  Zero-sharing tiny tasks: git-warm={gw_med:6.1f}ms  vepo={vc_med:6.1f}ms ({overhead_ratio:.2f}x)",
        flush=True,
    )
    print(
        f"  Storage: .vepo/compute physical={vepo_storage_after_s4['physical_bytes'] / 1024:.1f} KiB "
        f"(logical={vepo_storage_after_s4['logical_bytes'] / 1024:.1f} KiB) vs "
        f"10 git worktrees physical={git_worktrees_storage['physical_bytes'] / 1024:.1f} KiB "
        f"(logical={git_worktrees_storage['logical_bytes'] / 1024:.1f} KiB)",
        flush=True,
    )
    return {
        "zero_sharing_tiny_tasks": {
            "candidates": len(uniq_cands),
            "jobs": jobs,
            "repeats": repeats,
            "git_worktree_warm": {"wall": summarize_ms(gw_wall), "cpu": summarize_ms(gw_cpu)},
            "vepo_compute_cold": {"wall": summarize_ms(vc_wall), "cpu": summarize_ms(vc_cpu)},
            "vepo_vs_git_wall_ratio": overhead_ratio,
        },
        "storage_overhead": {
            "vepo_compute_dir": vepo_storage_after_s4,
            "git_10_worktrees": git_worktrees_storage,
            "physical_ratio_vepo_to_git": round(
                vepo_storage_after_s4["physical_bytes"] / git_worktrees_storage["physical_bytes"], 3
            )
            if git_worktrees_storage["physical_bytes"] > 0
            else 0.0,
            "logical_ratio_vepo_to_git": round(
                vepo_storage_after_s4["logical_bytes"] / git_worktrees_storage["logical_bytes"], 3
            )
            if git_worktrees_storage["logical_bytes"] > 0
            else 0.0,
        },
    }


# ---------------------------------------------------------------------------
# Markdown Report Generator (<out>/SUMMARY.md)
# ---------------------------------------------------------------------------

def fmt_kib(n_bytes: int) -> str:
    if n_bytes >= 1024 * 1024:
        return f"{n_bytes / (1024 * 1024):.2f} MiB"
    return f"{n_bytes / 1024:.1f} KiB"


def render_summary_markdown(results: Dict[str, Any]) -> str:
    meta = results["metadata"]
    lines: List[str] = [
        "# Shared Computation Architecture Benchmark Summary",
        "",
        "## Environment",
        "",
        f"- **Timestamp (UTC)**: `{meta.get('timestamp_utc')}`",
        f"- **OS**: `{meta.get('system')} {meta.get('macos_version', meta.get('release'))}` (`{meta.get('machine')}`)",
        f"- **CPU**: `{meta.get('cpu_model', 'unknown')}` "
        f"({meta.get('cpu_count_physical', meta.get('cpu_count_logical'))} physical / {meta.get('cpu_count_logical')} logical)",
        f"- **Python**: `{meta.get('python_version')}` | **Git**: `{meta.get('git_version')}`",
        f"- **Vepo**: `{meta.get('vepo_version')}` (`{meta.get('vepo_binary')}`)",
        f"- **Parameters**: `candidates={results['config']['candidates']}`, `jobs={results['config']['jobs']}`, `repeats={results['config']['repeats']}`",
        "",
    ]

    if "scenario_1_launch_overhead" in results:
        s1 = results["scenario_1_launch_overhead"]
        lines += [
            "## Scenario 1 — Launch Overhead Diagnostic (Git worktree vs `vepo run --no-capture`)",
            "",
            "| Probe | Git worktree median (ms) | Vepo `run --no-capture` median (ms) | Overhead (ms) | Ratio |",
            "|---|---:|---:|---:|---:|",
        ]
        for label, p in s1["probes"].items():
            lines.append(
                f"| `{label}` | {p['git_worktree']['median_ms']:.2f} | "
                f"{p['vepo_run_no_capture']['median_ms']:.2f} | "
                f"+{p['overhead_ms']:.2f} | {p['ratio']:.2f}x |"
            )
        lines.append("")

    if "scenario_2_competing_candidates" in results:
        s2 = results["scenario_2_competing_candidates"]
        lines += [
            f"## Scenario 2 — Competing Implementations (K Scaling at J={s2['jobs']})",
            "",
            "| K | Git Fresh (ms) | Git Warm (ms) | Git Manual Cache (ms) | Vepo Cold (ms) | Vepo Warm Re-verify (ms) | Vepo Marginal K+1 (ms) | Speedup vs Git Warm | CPU Speedup | Correctness |",
            "|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|",
        ]
        for k_str, row in s2["by_k"].items():
            ok = "PASS" if (row["correctness"] and row["correctness"]["all_match"]) else "FAIL"
            lines.append(
                f"| {k_str} | {row['git_worktree_fresh']['wall']['median_ms']:.1f} | "
                f"{row['git_worktree_warm']['wall']['median_ms']:.1f} | "
                f"{row['git_worktree_manual_cache_cold']['wall']['median_ms']:.1f} | "
                f"{row['vepo_compute_cold']['wall']['median_ms']:.1f} | "
                f"{row['vepo_compute_warm_reverify']['wall']['median_ms']:.1f} | "
                f"{row['vepo_compute_warm_marginal']['wall']['median_ms']:.1f} | "
                f"**{row['speedup_cold_vs_git_warm']:.2f}x** | "
                f"{row['cpu_speedup_cold_vs_git_warm']:.2f}x | {ok} |"
            )
        lines.append("")

    if "scenario_3_concurrency_scaling" in results:
        s3 = results["scenario_3_concurrency_scaling"]
        lines += [
            f"## Scenario 3 — Concurrency Scaling (K={s3['k']}, {s3['logical_tasks']} logical tasks)",
            "",
            "| Jobs (J) | Git Warm Wall (ms) | Git Manual Cache Wall (ms) | Vepo Cold Wall (ms) | Git Warm CPU (ms) | Vepo Cold CPU (ms) | Redundant Avoided | Wall Speedup | CPU Speedup |",
            "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for j_str, row in s3["by_jobs"].items():
            lines.append(
                f"| {j_str} | {row['git_worktree_warm']['wall']['median_ms']:.1f} | "
                f"{row['git_worktree_manual_cache']['wall']['median_ms']:.1f} | "
                f"{row['vepo_compute_cold']['wall']['median_ms']:.1f} | "
                f"{row['git_worktree_warm']['cpu']['median_ms']:.1f} | "
                f"{row['vepo_compute_cold']['cpu']['median_ms']:.1f} | "
                f"{row['vepo_compute_cold']['median_redundant_avoided']}/{s3['logical_tasks']} | "
                f"**{row['wall_speedup_vs_git_warm']:.2f}x** | "
                f"{row['cpu_speedup_vs_git_warm']:.2f}x |"
            )
        lines.append("")

    if "scenario_4_divergent_and_early_cutoff" in results:
        s4 = results["scenario_4_divergent_and_early_cutoff"]
        eq = s4["equivalence"]
        lines += [
            "## Scenario 4 — Divergent Revisions, Multi-Variant Builds & Early Cutoff",
            "",
            "| System | Wall Median (ms) | CPU Median (ms) | Notes |",
            "|---|---:|---:|---|",
            f"| `git-worktree-warm` | {s4['git_worktree_warm']['wall']['median_ms']:.1f} | "
            f"{s4['git_worktree_warm']['cpu']['median_ms']:.1f} | Full rebuild per candidate |",
            f"| `git-worktree-manual-cache` | {s4['git_worktree_manual_cache']['wall']['median_ms']:.1f} | "
            f"{s4['git_worktree_manual_cache']['cpu']['median_ms']:.1f} | Single clean-`main` cache only |",
            f"| `vepo-compute-batch` | {s4['vepo_compute']['wall']['median_ms']:.1f} | "
            f"{s4['vepo_compute']['cpu']['median_ms']:.1f} | "
            f"Speedup: **{s4['speedup_vs_git_warm']:.2f}x** vs git-warm, **{s4['speedup_vs_git_manual_cache']:.2f}x** vs manual-cache; "
            f"early_cutoffs={s4['vepo_compute']['median_early_cutoffs']}, "
            f"rebased_wall={s4['vepo_compute']['rebased_candidate_wall']['median_ms']:.1f}ms |",
            "",
            f"- **Exact Output Equivalence**: `{'PASS' if eq['all_verdicts_and_hashes_match'] else 'FAIL'}` "
            f"({eq['candidates_checked']} candidates checked, {eq.get('artifact_files_compared', 0)} artifact files compared, {len(eq['mismatches'])} mismatches)",
            f"- **Early Cutoff Output Identity**: `sdk/dist/` bytes identical on comment-only edit = `{eq['early_cutoff_sdk_bytes_identical']}`; "
            f"distinct on semantic Variant B edit = `{eq['variant_b_sdk_bytes_distinct']}`",
            "",
        ]

    if "scenario_5_limits_and_storage" in results:
        s5 = results["scenario_5_limits_and_storage"]
        z = s5["zero_sharing_tiny_tasks"]
        st = s5["storage_overhead"]
        lines += [
            "## Scenario 5 — Architecture Limits & Storage Overhead",
            "",
            "### Zero-Sharing Tiny-Task Probe (10 completely unique candidates, ~5ms tasks)",
            "",
            "| System | Wall Median (ms) | CPU Median (ms) | Ratio (Vepo / Git) |",
            "|---|---:|---:|---:|",
            f"| `git-worktree-warm` | {z['git_worktree_warm']['wall']['median_ms']:.1f} | "
            f"{z['git_worktree_warm']['cpu']['median_ms']:.1f} | 1.00x |",
            f"| `vepo-compute-batch` | {z['vepo_compute_cold']['wall']['median_ms']:.1f} | "
            f"{z['vepo_compute_cold']['cpu']['median_ms']:.1f} | {z['vepo_vs_git_wall_ratio']:.2f}x |",
            "",
            "### Storage Overhead (APFS/CoW Physical `st_blocks * 512` vs Logical `st_size`)",
            "",
            "| Store | Logical Size | Physical Allocated Size | Files |",
            "|---|---:|---:|---:|",
            f"| `.vepo/compute/` (multi-variant cache) | {fmt_kib(st['vepo_compute_dir']['logical_bytes'])} | "
            f"{fmt_kib(st['vepo_compute_dir']['physical_bytes'])} | {st['vepo_compute_dir']['files']} |",
            f"| 10 Built Git Worktrees | {fmt_kib(st['git_10_worktrees']['logical_bytes'])} | "
            f"{fmt_kib(st['git_10_worktrees']['physical_bytes'])} | {st['git_10_worktrees']['files']} |",
            "",
        ]

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Oracle Self-Test
# ---------------------------------------------------------------------------

def run_self_test_oracle() -> int:
    """Verify the equivalence oracle catches mutated artifact digests, file hashes, missing/extra keys, and 0-file runs."""
    with tempfile.TemporaryDirectory(prefix="vepo-oracle-selftest-") as tmp:
        repo = Path(tmp)
        core_digest = "a" * 64
        sdk_digest = "b" * 64

        core_bytes = b'{"package": "core"}\n'
        sdk_bytes = b"SDK_SIGNATURE = 'abc123'\n"

        for digest, rel_path, content in (
            (core_digest, "core/dist/bundle.json", core_bytes),
            (sdk_digest, "sdk/dist/sdk_compiled.py", sdk_bytes),
        ):
            art_dir = repo / ".vepo" / "compute" / "artifacts" / digest
            fpath = art_dir / "files" / rel_path
            fpath.parent.mkdir(parents=True, exist_ok=True)
            fpath.write_bytes(content)
            manifest = {
                "digest": digest,
                "entries": [
                    {
                        "rel_path": rel_path,
                        "kind": "file",
                        "executable": False,
                        "blake3": "0" * 64,
                        "size": len(content),
                        "link_target": None,
                    }
                ],
            }
            (art_dir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

        raw_report = {
            "reports": {
                "cand-1": [
                    {"step_name": "core:build", "status": "Executed", "exit_code": 0, "artifact_digest": core_digest},
                    {"step_name": "sdk:build", "status": "Executed", "exit_code": 0, "artifact_digest": sdk_digest},
                    {"step_name": "app:test_app", "status": "Executed", "exit_code": 0, "artifact_digest": None},
                ]
            },
            "total_wall_ms": 100,
            "total_cpu_ms": 80,
            "executed_count": 3,
            "cache_hit_count": 0,
            "coalesced_count": 0,
            "early_cutoff_count": 0,
            "failed_count": 0,
        }

        git_results = {
            "cand-1": CandidateRunResult(
                candidate="cand-1",
                passed=True,
                task_exit_codes={"core:build": 0, "sdk:build": 0, "app:test_app": 0},
                artifact_hashes={
                    "core/dist/bundle.json": hashlib.sha256(core_bytes).hexdigest(),
                    "sdk/dist/sdk_compiled.py": hashlib.sha256(sdk_bytes).hexdigest(),
                },
            )
        }

        # 1. Clean baseline must pass with 2 files compared
        expected_steps = list(git_results["cand-1"].task_exit_codes)
        roots = {"core:build": ["core/dist"], "sdk:build": ["sdk/dist"], "app:test_app": []}
        parsed_ok = parse_batch_report(
            raw_report, ["cand-1"], expected_steps=expected_steps, expected_outputs=roots, repo=repo, collect_hashes=True
        )
        eq_ok = verify_equivalence(git_results, parsed_ok["results"], ["cand-1"])
        assert eq_ok["all_verdicts_and_hashes_match"] is True, f"Expected pass, got {eq_ok}"
        assert eq_ok["artifact_files_compared"] == 2, f"Expected 2 files compared, got {eq_ok}"

        # 2. Mutating a single Vepo artifact file hash must fail
        mut_hash_res = {
            "cand-1": CandidateRunResult(
                candidate="cand-1",
                passed=True,
                task_exit_codes=dict(parsed_ok["results"]["cand-1"].task_exit_codes),
                artifact_hashes={
                    **parsed_ok["results"]["cand-1"].artifact_hashes,
                    "sdk/dist/sdk_compiled.py": "f" * 64,
                },
            )
        }
        eq_bad_hash = verify_equivalence(git_results, mut_hash_res, ["cand-1"])
        assert eq_bad_hash["all_verdicts_and_hashes_match"] is False, "Mutated file hash was not caught!"

        # 3. Mutating a single Vepo artifact_digest in BatchReport must fail
        mut_report = json.loads(json.dumps(raw_report))
        mut_report["reports"]["cand-1"][1]["artifact_digest"] = "deadbeef_nonexistent"
        parsed_bad_digest = parse_batch_report(
            mut_report, ["cand-1"], expected_steps=expected_steps, expected_outputs=roots, repo=repo, collect_hashes=True
        )
        eq_bad_digest = verify_equivalence(git_results, parsed_bad_digest["results"], ["cand-1"])
        assert eq_bad_digest["all_verdicts_and_hashes_match"] is False, "Mutated artifact_digest was not caught!"

        # 4. Missing output key in Vepo must fail
        missing_key_res = {
            "cand-1": CandidateRunResult(
                candidate="cand-1",
                passed=True,
                task_exit_codes=dict(parsed_ok["results"]["cand-1"].task_exit_codes),
                artifact_hashes={"core/dist/bundle.json": hashlib.sha256(core_bytes).hexdigest()},
            )
        }
        eq_missing = verify_equivalence(git_results, missing_key_res, ["cand-1"])
        assert eq_missing["all_verdicts_and_hashes_match"] is False, "Missing Vepo output file was not caught!"

        # 5. Extra output key in Vepo must fail
        extra_key_res = {
            "cand-1": CandidateRunResult(
                candidate="cand-1",
                passed=True,
                task_exit_codes=dict(parsed_ok["results"]["cand-1"].task_exit_codes),
                artifact_hashes={
                    **parsed_ok["results"]["cand-1"].artifact_hashes,
                    "sdk/dist/unexpected.txt": "0" * 64,
                },
            )
        }
        eq_extra = verify_equivalence(git_results, extra_key_res, ["cand-1"])
        assert eq_extra["all_verdicts_and_hashes_match"] is False, "Extra Vepo output file was not caught!"

        # 6. Zero compared files must fail
        empty_git = {"cand-1": CandidateRunResult(candidate="cand-1", passed=True, task_exit_codes={"core:build": 0})}
        empty_vepo = {"cand-1": CandidateRunResult(candidate="cand-1", passed=True, task_exit_codes={"core:build": 0})}
        eq_zero = verify_equivalence(empty_git, empty_vepo, ["cand-1"])
        assert eq_zero["all_verdicts_and_hashes_match"] is False, "Zero-file comparison was not caught!"
        assert eq_zero["artifact_files_compared"] == 0

    print("Oracle self-test PASSED (clean, mutated hash, mutated digest, missing key, extra key, 0-file guard).")
    return 0


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------

def parse_int_list(raw: str) -> List[int]:
    vals = [int(x.strip()) for x in raw.split(",") if x.strip()]
    if not vals:
        raise argparse.ArgumentTypeError("expected at least one integer")
    return vals


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vepo", type=Path, help="Path to the vepo binary")
    parser.add_argument("--out", type=Path, help="Output directory for results.json and SUMMARY.md")
    parser.add_argument("--candidates", type=parse_int_list, default=[1, 3, 5, 10], help="Comma-separated K values")
    parser.add_argument("--jobs", type=parse_int_list, default=[1, 2, 4, 8], help="Comma-separated worker counts J")
    parser.add_argument("--repeats", type=int, default=3, help="Number of timed repetitions per configuration")
    parser.add_argument("--launch-iters", type=int, default=20, help="Iterations per probe in Scenario 1")
    parser.add_argument("--scenarios", type=parse_int_list, default=[1, 2, 3, 4, 5], help="Scenarios to run (1..5)")
    parser.add_argument("--self-test-oracle", action="store_true", help="Run built-in equivalence oracle self-test and exit")
    parser.add_argument("--keep-tmp", action="store_true", help="Keep temporary fixture directory for inspection")
    args = parser.parse_args(argv)

    if args.self_test_oracle:
        if not __debug__:
            parser.error("--self-test-oracle requires assertions enabled")
        return run_self_test_oracle()

    if args.vepo is None or args.out is None:
        parser.error("--vepo and --out are required unless --self-test-oracle is specified")

    if args.repeats < 1 or args.launch_iters < 1 or min(*args.jobs, *args.candidates) < 1:
        parser.error("repeats, launch iterations, jobs and candidate counts must be positive")
    vepo_bin = args.vepo.resolve()
    if not vepo_bin.exists():
        print(f"ERROR: vepo binary not found at {vepo_bin}", file=sys.stderr)
        return 2

    out_dir = args.out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    tmp_root = Path(tempfile.mkdtemp(prefix="vepo-sc-bench-"))
    env = clean_env({"VEPO_SKELETON_DIR": str(tmp_root / "skeletons")})

    need_compute = any(s in args.scenarios for s in (2, 3, 4, 5))
    if need_compute:
        ok, err = check_vepo_compute_available(vepo_bin, env)
        if not ok:
            print(
                f"ERROR: `{vepo_bin} compute --help` failed ({err}). "
                f"Build Vepo with Shared Computation support or pass --scenarios 1.",
                file=sys.stderr,
            )
            if not args.keep_tmp:
                shutil.rmtree(tmp_root, ignore_errors=True)
            return 2

    try:
        repo = tmp_root / "fixture-repo"
        print(f"Generating deterministic synthetic multi-package repo at {repo}...", flush=True)
        create_base_fixture_repo(repo, vepo_bin, env)

        default_jobs = 4 if 4 in args.jobs else max(args.jobs)
        max_k = max(args.candidates)
        if max_k > 10:
            raise ValueError("--candidates values must be <= 10 (fixture defines 10 competing candidates)")

        results: Dict[str, Any] = {
            "metadata": collect_hardware_metadata(vepo_bin, env),
            "config": {
                "candidates": args.candidates,
                "jobs": args.jobs,
                "default_jobs": default_jobs,
                "repeats": args.repeats,
                "launch_iters": args.launch_iters,
                "scenarios": args.scenarios,
            },
        }

        if 1 in args.scenarios:
            results["scenario_1_launch_overhead"] = run_scenario_1_launch_overhead(
                repo, vepo_bin, env, args.launch_iters
            )

        competing_cands: List[str] = []
        expected_pass: Dict[str, bool] = {}
        if any(s in args.scenarios for s in (2, 3, 5)):
            competing_cands, expected_pass = setup_competing_candidates(repo, vepo_bin, env)

        if 2 in args.scenarios:
            results["scenario_2_competing_candidates"] = run_scenario_2_competing(
                repo, vepo_bin, env, competing_cands, expected_pass, args.candidates, default_jobs, args.repeats
            )

        if 3 in args.scenarios:
            results["scenario_3_concurrency_scaling"] = run_scenario_3_concurrency(
                repo, vepo_bin, env, competing_cands, args.jobs, args.repeats
            )

        if 4 in args.scenarios:
            results["scenario_4_divergent_and_early_cutoff"] = run_scenario_4_divergent(
                repo, vepo_bin, env, default_jobs, args.repeats
            )

        if 5 in args.scenarios:
            results["scenario_5_limits_and_storage"] = run_scenario_5_limits_and_storage(
                repo, vepo_bin, env, competing_cands, default_jobs, args.repeats
            )

        results_path = out_dir / "results.json"
        summary_path = out_dir / "SUMMARY.md"
        results_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        summary_path.write_text(render_summary_markdown(results) + "\n", encoding="utf-8")
        print(f"\nWrote {results_path} and {summary_path}", flush=True)

        failures: List[str] = []
        if "scenario_2_competing_candidates" in results:
            s2 = results["scenario_2_competing_candidates"]
            for k_str, row in s2.get("by_k", {}).items():
                corr = row.get("correctness")
                if not corr or not corr.get("all_match", False):
                    failures.append(f"Scenario 2 (K={k_str}) correctness check failed")
        if "scenario_4_divergent_and_early_cutoff" in results:
            s4 = results["scenario_4_divergent_and_early_cutoff"]
            eq = s4.get("equivalence")
            if not eq or not eq.get("all_verdicts_and_hashes_match", False):
                failures.append("Scenario 4 equivalence check (all_verdicts_and_hashes_match) failed")

        if failures:
            for msg in failures:
                print(f"ERROR: {msg}", file=sys.stderr)
            return 1
        return 0
    finally:
        if args.keep_tmp:
            print(f"Kept temporary fixture directory: {tmp_root}", flush=True)
        else:
            shutil.rmtree(tmp_root, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
