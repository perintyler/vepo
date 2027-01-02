"""Eight independent maintenance edits against Vepo's own benchmark tools.

Use a fresh checkout at BASE and supply the same isolated environment to
tasks() and both benchmark arms. Run CHECK from each checkout root. Its ten
stdlib tests need neither an installed Vepo executable nor network access.
The two regressions in queue selection and reporting are intentional.
"""

from pathlib import Path
import stat
import subprocess
import sys

BASE = "7c7561cca55d6a483f6675031c96b66eb0ffb3d5"

# Pass source in argv so workers need only the pinned checkout. Isolate the
# interpreter from installed packages and leave the source tree unchanged.
_CHECK = """\
import sys
import unittest

sys.path.insert(0, "scripts")
if sys.version_info < (3, 10):
    # One unselected helper annotates an argument as Path | None. Postpone
    # annotation evaluation for this module without changing its source.
    import __future__
    import importlib.util

    name = "test_git_workflow_bench"
    spec = importlib.util.find_spec(name)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    code = compile(spec.loader.get_source(name), spec.origin, "exec",
                   flags=__future__.annotations.compiler_flag, dont_inherit=True)
    exec(code, module.__dict__)

targets = [
    "test_proc_sampler.ParseTest.test_cpu_time_formats",
    "test_queue_bench.Search.test_unexpected_tree",
    "test_audit_workflow_bench.AuditTests.test_complete_and_explicit_pin",
    "test_git_workflow_bench.EverydayOutputTest.test_status_requires_same_revision_and_per_path_operation_census",
    "test_bench_guard.BenchGuardTests.test_invalid_parameters_and_overflowed_limits",
    "test_bench_guard.BenchGuardTests.test_integer_subclasses_are_valid_core_counts",
    "test_shared_compute_bench.BatchReport.test_requested_candidates_and_steps_must_be_exact",
    "test_shared_compute_bench.BatchReport.test_empty_or_duplicate_reports_cannot_be_counted_as_successful",
    "test_queue_bench.Search.test_budget_and_immutable_order",
    "test_queue_bench.QueueReportTests.test_typed_fields",
]
suite = unittest.defaultTestLoader.loadTestsFromNames(targets)
result = unittest.TextTestRunner(verbosity=0).run(suite)
if (result.testsRun != len(targets) or result.errors or result.skipped
        or result.unexpectedSuccesses or result.expectedFailures):
    sys.exit(2)

# Unittest appends a parameter description to subtest IDs. Only assertions
# from the two negative controls above are expected rejections (exit 23).
failed = {case.id().partition(" (")[0] for case, _ in result.failures}
if not failed.issubset(targets[-2:]):
    sys.exit(2)
sys.exit(23 if failed else 0)
"""
CHECK: list[str] = [sys.executable, "-I", "-B", "-S", "-c", _CHECK]

_EDITS = (
    # Parse optional day prefixes without separately scanning the same text.
    ("proc_sampler", '''    days = 0
    if "-" in text:
        d, text = text.split("-", 1)
        days = int(d)''', '''    d, sep, text = text.rpartition("-")
    days = int(d) if sep else 0'''),
    # Extract just the Git mode without building a list.
    ("queue_verify", 'mode = spec["base"][path].split(":", 1)[0]',
     'mode = spec["base"][path].partition(":")[0]'),
    # Always return a boolean, including invalid and zero object IDs.
    ("audit_workflow_bench", 'return isinstance(value, str) and re.fullmatch(f"[0-9a-f]{{{length}}}", value) and int(value, 16)',
     'return bool(isinstance(value, str) and re.fullmatch(f"[0-9a-f]{{{length}}}", value) and value.strip("0"))'),
    # Restrict matching status and stat revision tokens to lowercase hex.
    ("git_workflow_bench", r'''row = re.findall(r"^ +work +(\w+) +\((\d+) ops\)$", out, re.M)
    header = re.match(r"Delta (\w+) \((\d+) ops, 0 conflicts\):\n", stat)''',
     r'''row = re.findall(r"^ +work +([0-9a-f]+) +\((\d+) ops\)$", out, re.M)
    header = re.match(r"Delta ([0-9a-f]+) \((\d+) ops, 0 conflicts\):\n", stat)'''),
    # Use the same sampled load for validation and comparison.
    ("bench_guard", """        if not isinstance(loads, (list, tuple)) or not loads or not _valid_load(loads[0]):
            reasons.append(f"invalid one-minute load at {when} (expected a finite nonnegative loadavg entry)")
            continue
        load = loads[0]""", """        load = loads[0] if isinstance(loads, (list, tuple)) and loads else None
        if not _valid_load(load):
            reasons.append(f"invalid one-minute load at {when} (expected a finite nonnegative loadavg entry)")
            continue"""),
    # Reuse the set built for duplicate detection.
    ("bench-shared-compute", '''or len(set(names)) != len(names)):
            raise ValueError(f"Expected nonempty, distinct {kind} names")
        return set(names)''', '''or len(unique := set(names)) != len(names)):
            raise ValueError(f"Expected nonempty, distinct {kind} names")
        return unique'''),
    # Negative controls: spend one probe past budget, and count bool as int.
    ("queue_bench", "if left == 0:", "if left < 0:"),
    ("queue_report", "if type(trial) is not int or trial < 0:",
     "if not isinstance(trial, int) or trial < 0:"),
)


def tasks(repo: Path, env: dict[str, str]) -> list[dict]:
    """Validate the pinned input before timing and return disjoint literal edits."""
    def git(*args):
        return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=repo, env=env)

    if git("rev-parse", "HEAD").strip() != BASE.encode() or git(
        "status", "--porcelain", "--ignored", "--", "scripts"
    ):
        raise ValueError(f"expected clean scripts at {BASE}")

    result = []
    for i, (module, old, new) in enumerate(_EDITS):
        path = f"scripts/{module}.py"
        source = repo / path
        # All eight targets have Git mode 100644. Check the actual bytes and
        # executable bits even if the host ignores mode changes or converts EOLs.
        mode = source.lstat().st_mode
        if not stat.S_ISREG(mode) or mode & 0o111:
            raise ValueError(f"expected a regular non-executable file at {path}")
        blob = git("show", f"{BASE}:{path}")
        if source.read_bytes() != blob or blob.count(old.encode()) != 1 or old == new:
            raise ValueError(f"expected unique replacement in the pinned bytes of {path}")
        item = dict(id=f"cand-{i:02d}", kind="replace", file=path, old=old, new=new)
        if module in ("queue_bench", "queue_report"):
            item["should_fail"] = True
        result.append(item)
    if len({task["file"] for task in result}) != len(result):
        raise ValueError("expected disjoint edits")
    return result
