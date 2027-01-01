#!/usr/bin/env python3
"""Independent Test-Identity Oracle for Vepo Review (`vepo-review-v1`).

Usage:
    python3 -IB test_identity_oracle.py <evidence.json>

Exit codes:
    0: ok (no violations)
    1: violations detected
    2: CLI usage, I/O, or JSON parse error
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

SCHEMA_VERSION = "vepo-review-v1"

BLOCKING_ROW_STATUSES = frozenset(
    {
        "missing_test",
        "false_pass_detected",
        "inconclusive",
        "timeout",
        "conflict",
        "missing_tool",
        "stale_identity",
        "target_changed",
        "untested_cell",
    }
)

BLOCKING_EXECUTION_STATUSES = frozenset(
    {
        "inconclusive",
        "conflict",
        "timeout",
        "missing_tool",
    }
)

PARSED_FORMATS = frozenset({"cargo", "pytest", "custom"})

ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")

# Cargo:
#   test foo::bar ... ok
#   test foo::bar ... FAILED
#   test foo::bar ... ignored
#   test foo::bar ... ignored, reason
#   test foo::bar - should panic ... ok
CARGO_TEST_LINE_RE = re.compile(
    r"^\s*test\s+(?P<name>.+?)(?:\s+-\s+should panic)?\s+\.\.\.\s+(?P<outcome>ok|FAILED|ignored)(?:\b.*)?\s*$"
)
CARGO_SUMMARY_RE = re.compile(
    r"test result:\s*(?P<result>ok|FAILED)\.\s+"
    r"(?P<passed>\d+)\s+passed;\s+"
    r"(?P<failed>\d+)\s+failed;\s+"
    r"(?P<ignored>\d+)\s+ignored;"
)

# Pytest:
#   tests/test_x.py::test_a PASSED [ 50%]
#   test_a FAILED
#   PASSED tests/test_x.py::test_a
#   FAILED tests/test_x.py::test_a - AssertionError: ...
PYTEST_SUFFIX_RE = re.compile(
    r"^\s*(?P<name>[A-Za-z0-9_./:-]+(?:\[[^\]]*\])?)\s+"
    r"(?P<outcome>PASSED|FAILED|SKIPPED|ERROR)"
    r"(?:\s+\([^)]*\))?(?:\s+\[\s*\d+%\s*\])?(?:\s+-.*)?\s*$"
)
PYTEST_PREFIX_RE = re.compile(
    r"^\s*(?P<outcome>PASSED|FAILED|ERROR)\s+"
    r"(?P<name>[A-Za-z0-9_./:-]+(?:\[[^\]]*\])?)"
    r"(?:\s+-.*)?\s*$"
)
PYTEST_ZERO_RE = re.compile(r"\b(?:no tests ran|collected 0 items)\b", re.IGNORECASE)

# Custom markers:
#   TEST_PASS:<name>
#   TEST_FAIL:<name>
#   TEST_SKIP:<name>
CUSTOM_MARKER_RE = re.compile(
    r"(?:^|\s)TEST_(?P<outcome>PASS|FAIL|SKIP):(?P<name>[^\s,;]+)"
)


@dataclass
class ParsedLogs:
    passed: set[str] = field(default_factory=set)
    failed: set[str] = field(default_factory=set)
    skipped: set[str] = field(default_factory=set)
    detected_parsers: set[str] = field(default_factory=set)
    cargo_summary_passed: int | None = None
    cargo_summary_failed: int | None = None
    cargo_summary_ignored: int | None = None
    zero_tests_observed: bool = False

    @property
    def has_test_output(self) -> bool:
        return bool(
            self.passed
            or self.failed
            or self.skipped
            or self.detected_parsers
            or self.zero_tests_observed
        )


def strip_ansi(text: str) -> str:
    return ANSI_ESCAPE_RE.sub("", text)


def parse_logs(stdout_excerpt: str, stderr_excerpt: str) -> ParsedLogs:
    """Independently parse Cargo, pytest, and custom test markers from logs."""
    result = ParsedLogs()
    combined = strip_ansi(f"{stdout_excerpt or ''}\n{stderr_excerpt or ''}")

    cargo_passed_sum = 0
    cargo_failed_sum = 0
    cargo_ignored_sum = 0
    saw_cargo_summary = False

    for raw_line in combined.splitlines():
        line = raw_line.rstrip("\r")

        # 1. Custom markers (may appear anywhere on a line, possibly multiple)
        for m in CUSTOM_MARKER_RE.finditer(line):
            result.detected_parsers.add("custom")
            outcome = m.group("outcome")
            name = m.group("name").strip()
            if outcome == "PASS":
                result.passed.add(name)
            elif outcome == "FAIL":
                result.failed.add(name)
            elif outcome == "SKIP":
                result.skipped.add(name)

        # 2. Cargo summary line
        cm_sum = CARGO_SUMMARY_RE.search(line)
        if cm_sum:
            result.detected_parsers.add("cargo")
            saw_cargo_summary = True
            cargo_passed_sum += int(cm_sum.group("passed"))
            cargo_failed_sum += int(cm_sum.group("failed"))
            cargo_ignored_sum += int(cm_sum.group("ignored"))
            continue

        # 3. Cargo individual test line
        cm = CARGO_TEST_LINE_RE.match(line)
        if cm:
            result.detected_parsers.add("cargo")
            name = cm.group("name").strip()
            outcome = cm.group("outcome")
            if outcome == "ok":
                result.passed.add(name)
            elif outcome == "FAILED":
                result.failed.add(name)
            elif outcome == "ignored":
                result.skipped.add(name)
            continue

        # 4. Pytest lines
        pm = PYTEST_SUFFIX_RE.match(line) or PYTEST_PREFIX_RE.match(line)
        if pm:
            result.detected_parsers.add("pytest")
            name = pm.group("name").strip()
            outcome = pm.group("outcome")
            if outcome == "PASSED":
                result.passed.add(name)
            elif outcome in {"FAILED", "ERROR"}:
                result.failed.add(name)
            elif outcome == "SKIPPED":
                result.skipped.add(name)
            continue

        # 5. Pytest zero-tests markers
        if PYTEST_ZERO_RE.search(line):
            result.detected_parsers.add("pytest")
            result.zero_tests_observed = True

    if saw_cargo_summary:
        result.cargo_summary_passed = cargo_passed_sum
        result.cargo_summary_failed = cargo_failed_sum
        result.cargo_summary_ignored = cargo_ignored_sum
        if cargo_passed_sum == 0 and cargo_failed_sum == 0:
            result.zero_tests_observed = True

    return result


def is_strict_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def name_matches(target: str, candidates: Iterable[str]) -> bool:
    """Match exact test name or qualified suffix (`::target`)."""
    suffix = f"::{target}"
    for cand in candidates:
        if cand == target or cand.endswith(suffix):
            return True
    return False


def names_compatible(a: str, b: str) -> bool:
    return a == b or a.endswith(f"::{b}") or b.endswith(f"::{a}")


def row_references_id(row: dict[str, Any], target_id: str) -> bool:
    if not target_id:
        return True
    if row.get("head_id") == target_id or row.get("composed_id") == target_id:
        return True
    ordered = row.get("ordered_input_ids")
    if isinstance(ordered, list) and target_id in ordered:
        return True
    return False


def _add_violation(
    violations: list[dict[str, Any]],
    code: str,
    row_id: str | None,
    detail: str,
) -> None:
    violations.append({"code": code, "row_id": row_id, "detail": detail})


def _check_row(
    row: dict[str, Any],
    violations: list[dict[str, Any]],
) -> bool:
    """Validate a single EvidenceRow. Returns True if the row has no violations."""
    start_count = len(violations)
    row_id = row.get("row_id")
    if not isinstance(row_id, str) or not row_id:
        row_id = None

    status = row.get("status")
    exit_code = row.get("exit_code")
    role = row.get("role")
    reuse_source = row.get("reuse_source")

    expected_raw = row.get("expected_tests")
    expected_tests: list[str] = (
        [x for x in expected_raw if isinstance(x, str)]
        if isinstance(expected_raw, list)
        else []
    )

    actual_tests = row.get("actual_tests")
    if not isinstance(actual_tests, dict):
        actual_tests = {}

    passed = (
        [x for x in actual_tests.get("passed", []) if isinstance(x, str)]
        if isinstance(actual_tests.get("passed"), list)
        else []
    )
    failed = (
        [x for x in actual_tests.get("failed", []) if isinstance(x, str)]
        if isinstance(actual_tests.get("failed"), list)
        else []
    )
    skipped = (
        [x for x in actual_tests.get("skipped", []) if isinstance(x, str)]
        if isinstance(actual_tests.get("skipped"), list)
        else []
    )
    total_executed = actual_tests.get("total_executed")
    parser = actual_tests.get("parser")

    logs = row.get("logs")
    if not isinstance(logs, dict):
        logs = {}
    stdout_excerpt = logs.get("stdout_excerpt") if isinstance(logs.get("stdout_excerpt"), str) else ""
    stderr_excerpt = logs.get("stderr_excerpt") if isinstance(logs.get("stderr_excerpt"), str) else ""
    truncated = bool(logs.get("truncated", False))

    parsed = parse_logs(stdout_excerpt, stderr_excerpt)

    # 1. Internal consistency of actual_tests
    overlap_pf = set(passed) & set(failed)
    if overlap_pf:
        _add_violation(
            violations,
            "contradictory_actual_tests",
            row_id,
            f"Tests listed in both actual_tests.passed and actual_tests.failed: {sorted(overlap_pf)}",
        )
    overlap_ps = set(passed) & set(skipped)
    if overlap_ps:
        _add_violation(
            violations,
            "contradictory_actual_tests",
            row_id,
            f"Tests listed in both actual_tests.passed and actual_tests.skipped: {sorted(overlap_ps)}",
        )

    if is_strict_int(total_executed):
        if total_executed < len(passed) + len(failed):
            _add_violation(
                violations,
                "inconsistent_total_executed",
                row_id,
                f"actual_tests.total_executed ({total_executed}) is less than "
                f"len(passed)+len(failed) ({len(passed) + len(failed)})",
            )
    elif status == "passed":
        _add_violation(
            violations,
            "invalid_total_executed",
            row_id,
            f"actual_tests.total_executed must be an integer, got {total_executed!r}",
        )

    # 2. Independent log re-parsing cross-checks
    for claimed in passed:
        if name_matches(claimed, parsed.failed) and not name_matches(claimed, parsed.passed):
            _add_violation(
                violations,
                "log_contradiction_failed_claimed_passed",
                row_id,
                f"Test {claimed!r} claimed in actual_tests.passed but logs show it FAILED",
            )
        elif name_matches(claimed, parsed.skipped) and not name_matches(claimed, parsed.passed):
            _add_violation(
                violations,
                "log_contradiction_skipped_claimed_passed",
                row_id,
                f"Test {claimed!r} claimed in actual_tests.passed but logs show it was skipped/ignored",
            )
        elif not truncated and (
            parsed.has_test_output or parser in PARSED_FORMATS or parser == "exit_code_only"
        ):
            if not name_matches(claimed, parsed.passed):
                _add_violation(
                    violations,
                    "log_contradiction_unobserved_pass",
                    row_id,
                    f"Test {claimed!r} claimed in actual_tests.passed but not observed as passed in logs",
                )

    for log_fail in sorted(parsed.failed):
        if not any(names_compatible(log_fail, af) for af in failed):
            if status == "passed" or parser in PARSED_FORMATS or parsed.has_test_output:
                _add_violation(
                    violations,
                    "log_contradiction_unreported_failure",
                    row_id,
                    f"Logs show test {log_fail!r} FAILED, but it is missing from actual_tests.failed",
                )

    if (
        not truncated
        and parsed.has_test_output
        and len(parsed.passed) == 0
        and len(parsed.failed) == 0
        and (parsed.cargo_summary_passed in (None, 0))
        and (parsed.cargo_summary_failed in (None, 0))
        and is_strict_int(total_executed)
        and total_executed > 0
    ):
        _add_violation(
            violations,
            "log_contradiction_zero_executed",
            row_id,
            f"actual_tests.total_executed is {total_executed}, but independent log parsing observed 0 executed tests",
        )

    # 3. Clean replay must not report cached reuse
    if role == "clean_replay" and reuse_source in {"warm_slot", "cached_target"}:
        _add_violation(
            violations,
            "clean_replay_used_cache",
            row_id,
            f"clean_replay row has non-clean reuse_source={reuse_source!r}",
        )

    # 4. No False Passes invariant when status == "passed"
    if status == "passed":
        if not is_strict_int(exit_code) or exit_code != 0:
            _add_violation(
                violations,
                "passed_with_nonzero_exit",
                row_id,
                f"Row has status='passed' but exit_code={exit_code!r} (must be 0)",
            )

        if failed:
            _add_violation(
                violations,
                "passed_with_failed_tests",
                row_id,
                f"Row has status='passed' but actual_tests.failed is non-empty: {failed}",
            )

        test_parsing_applies = parser != "exit_code_only"
        if (test_parsing_applies or expected_tests) and (
            not is_strict_int(total_executed) or total_executed <= 0
        ):
            _add_violation(
                violations,
                "passed_with_zero_executed",
                row_id,
                f"Row has status='passed' with parser={parser!r} and expected_tests={expected_tests}, "
                f"but actual_tests.total_executed={total_executed!r} (must be > 0)",
            )

        for exp in expected_tests:
            if not name_matches(exp, passed):
                if name_matches(exp, skipped):
                    _add_violation(
                        violations,
                        "expected_test_skipped",
                        row_id,
                        f"Expected test {exp!r} was skipped/ignored rather than passed on a status='passed' row",
                    )
                else:
                    _add_violation(
                        violations,
                        "missing_expected_test",
                        row_id,
                        f"Expected test {exp!r} is missing from actual_tests.passed on a status='passed' row",
                    )

    return len(violations) == start_count


def verify_evidence(payload: dict[str, Any]) -> dict[str, Any]:
    """Verify all Test-Identity invariants on a `vepo-review-v1` payload."""
    violations: list[dict[str, Any]] = []

    if payload.get("schema_version") != SCHEMA_VERSION:
        _add_violation(
            violations,
            "invalid_schema_version",
            None,
            f"Expected schema_version={SCHEMA_VERSION!r}, got {payload.get('schema_version')!r}",
        )

    rows_raw = payload.get("rows")
    if not isinstance(rows_raw, list):
        _add_violation(
            violations,
            "invalid_rows",
            None,
            f"Top-level 'rows' must be a list, got {type(rows_raw).__name__}",
        )
        rows: list[dict[str, Any]] = []
    else:
        rows = []
        for idx, item in enumerate(rows_raw):
            if not isinstance(item, dict):
                _add_violation(
                    violations,
                    "invalid_row_object",
                    None,
                    f"rows[{idx}] must be an object, got {type(item).__name__}",
                )
            else:
                rows.append(item)

    # Validate each row and track which rows are clean (violation-free)
    clean_rows: list[dict[str, Any]] = []
    blocking_reasons: list[str] = []
    has_base_control = False

    for row in rows:
        if row.get("role") == "base_control":
            has_base_control = True
        row_ok = _check_row(row, violations)
        if row_ok:
            clean_rows.append(row)
        status = row.get("status")
        if isinstance(status, str) and status in BLOCKING_ROW_STATUSES:
            rid = row.get("row_id") or "<unknown>"
            blocking_reasons.append(f"row {rid} has status={status!r}")

    # Invariant: Base control required
    if not has_base_control:
        _add_violation(
            violations,
            "missing_base_control",
            None,
            "Evidence must contain at least one row with role='base_control'",
        )

    # Invariant: Execution status vs reviewer decision (approval_eligible / approval_blockers)
    coverage = payload.get("coverage")
    if isinstance(coverage, dict):
        skipped_cells = coverage.get("skipped_cells", 0)
        executed_cells = coverage.get("executed_cells")
        requested_cells = coverage.get("requested_cells")
        inconclusive_cells = coverage.get("inconclusive_cells", 0)
        conflicted_cells = coverage.get("conflicted_cells", 0)

        if is_strict_int(skipped_cells) and skipped_cells > 0:
            blocking_reasons.append(f"coverage.skipped_cells={skipped_cells} > 0")
        if (
            is_strict_int(executed_cells)
            and is_strict_int(requested_cells)
            and executed_cells < requested_cells
        ):
            blocking_reasons.append(
                f"coverage.executed_cells ({executed_cells}) < coverage.requested_cells ({requested_cells})"
            )
        if is_strict_int(inconclusive_cells) and inconclusive_cells > 0:
            blocking_reasons.append(f"coverage.inconclusive_cells={inconclusive_cells} > 0")
        if is_strict_int(conflicted_cells) and conflicted_cells > 0:
            blocking_reasons.append(f"coverage.conflicted_cells={conflicted_cells} > 0")

    execution_status = payload.get("execution_status")
    if isinstance(execution_status, str) and execution_status in BLOCKING_EXECUTION_STATUSES:
        blocking_reasons.append(f"execution_status={execution_status!r}")

    if payload.get("reviewer_decision") == "inconclusive":
        blocking_reasons.append("reviewer_decision='inconclusive'")

    if blocking_reasons:
        approval_eligible = payload.get("approval_eligible")
        if approval_eligible is not False:
            _add_violation(
                violations,
                "approval_eligible_must_be_false",
                None,
                f"approval_eligible must be false because: {'; '.join(blocking_reasons)}",
            )

        blockers = payload.get("approval_blockers")
        valid_blockers = (
            [b for b in blockers if isinstance(b, str) and b.strip()]
            if isinstance(blockers, list)
            else []
        )
        if not valid_blockers:
            _add_violation(
                violations,
                "missing_approval_blockers",
                None,
                f"approval_blockers must be non-empty because: {'; '.join(blocking_reasons)}",
            )

    # Invariant: Repair verification
    findings = payload.get("findings")
    if isinstance(findings, list):
        for idx, finding in enumerate(findings):
            if not isinstance(finding, dict):
                continue
            svr = finding.get("smallest_verified_repair")
            if not isinstance(svr, dict):
                continue
            if svr.get("verified_on_clean_replay") is not True:
                continue

            fid = finding.get("finding_id") or f"findings[{idx}]"
            repair_id = svr.get("repair_id") if isinstance(svr.get("repair_id"), str) else ""

            # (a) Oracle failed on the broken candidate
            has_candidate_failure = any(
                r.get("role") == "head_candidate"
                and (
                    r.get("status") in {"failed", "false_pass_detected", "missing_test"}
                    or (is_strict_int(r.get("exit_code")) and r.get("exit_code") != 0)
                )
                for r in rows
            )
            if not has_candidate_failure:
                _add_violation(
                    violations,
                    "repair_missing_candidate_failure",
                    None,
                    f"Finding {fid!r} marks verified_on_clean_replay=true, but no failing "
                    f"head_candidate row proves the oracle failed on the broken candidate",
                )

            # (b) Oracle passed on the repair candidate (must be a valid, clean pass)
            has_repair_pass = any(
                r.get("role") == "repair_candidate"
                and r.get("status") == "passed"
                and row_references_id(r, repair_id)
                for r in clean_rows
            )
            if not has_repair_pass:
                _add_violation(
                    violations,
                    "repair_missing_repair_pass",
                    None,
                    f"Finding {fid!r} marks verified_on_clean_replay=true (repair_id={repair_id!r}), "
                    f"but no valid passing repair_candidate row matches it",
                )

            # (c) Oracle passed on an independent clean_replay row (must be a valid, clean pass)
            has_clean_replay_pass = any(
                r.get("role") == "clean_replay"
                and r.get("status") == "passed"
                and row_references_id(r, repair_id)
                for r in clean_rows
            )
            if not has_clean_replay_pass:
                _add_violation(
                    violations,
                    "repair_missing_clean_replay_pass",
                    None,
                    f"Finding {fid!r} marks verified_on_clean_replay=true (repair_id={repair_id!r}), "
                    f"but no valid passing clean_replay row matches it",
                )

    return {
        "oracle": "test_identity",
        "ok": len(violations) == 0,
        "violations": violations,
    }


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1 or args[0] in {"-h", "--help"}:
        print("Usage: python3 -IB test_identity_oracle.py <evidence.json>", file=sys.stderr)
        return 2

    path = Path(args[0])
    try:
        raw_text = path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"Error reading {path}: {exc}", file=sys.stderr)
        return 2

    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        print(f"Error parsing JSON in {path}: {exc}", file=sys.stderr)
        return 2

    if not isinstance(payload, dict):
        print(f"Error: top-level JSON in {path} must be an object", file=sys.stderr)
        return 2

    verdict = verify_evidence(payload)
    print(json.dumps(verdict, indent=2))
    return 0 if verdict["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
