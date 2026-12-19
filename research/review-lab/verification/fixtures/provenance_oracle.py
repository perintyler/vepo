#!/usr/bin/env python3
"""Independent Provenance & Integrity Oracle for Vepo Review (`vepo-review-v1`).

Usage:
    python3 -IB provenance_oracle.py <evidence.json>
        [--expected-base <oid>]
        [--expected-head <id>]
        [--expected-tool-sha <sha>]

Exit codes:
    0: ok (no violations)
    1: violations detected
    2: usage or JSON parse error
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "vepo-review-v1"

VALID_ROLES = frozenset(
    {
        "base_control",
        "head_candidate",
        "clean_replay",
        "falsification",
        "repair_candidate",
    }
)

VALID_STATUSES = frozenset(
    {
        "passed",
        "failed",
        "inconclusive",
        "conflict",
        "timeout",
        "missing_tool",
        "stale_identity",
        "target_changed",
        "missing_test",
        "false_pass_detected",
    }
)

VALID_REUSE_SOURCES = frozenset(
    {
        "cold",
        "warm_slot",
        "cached_target",
        "clean_replay",
        "unknown",
    }
)

HEX_40_RE = re.compile(r"^[0-9a-fA-F]{40}$")
HEX_64_RE = re.compile(r"^[0-9a-fA-F]{64}$")
HEX_NONEMPTY_RE = re.compile(r"^[0-9a-fA-F]+$")

SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("github_token", re.compile(r"(?:ghp_|gho_|github_pat_)[A-Za-z0-9_]{4,}")),
    ("aws_access_key", re.compile(r"(?<![A-Z0-9])AKIA[0-9A-Z]{16}(?![A-Z0-9])")),
    ("private_key", re.compile(r"-----BEGIN [^\n]*PRIVATE KEY-----")),
    ("bearer_token", re.compile(r"\bBearer\s+[A-Za-z0-9._-]{16,}")),
    (
        "secret_assignment",
        re.compile(
            r"(?i)(api_key|secret|token|password)\s*=\s*[\"']?([^\s\"'<>\[*]{6,})"
        ),
    ),
)

REDACTED_PLACEHOLDERS = frozenset({"REDACTED", "[REDACTED]", "<REDACTED>"})


def _is_non_empty_str(value: Any) -> bool:
    return isinstance(value, str) and len(value.strip()) > 0


def _is_exact_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _is_hex40(value: Any) -> bool:
    return isinstance(value, str) and bool(HEX_40_RE.match(value))


def _is_hex64(value: Any) -> bool:
    return isinstance(value, str) and bool(HEX_64_RE.match(value))


def _is_non_empty_hex(value: Any) -> bool:
    return isinstance(value, str) and bool(HEX_NONEMPTY_RE.match(value))


def _is_non_empty_str_list(value: Any) -> bool:
    return (
        isinstance(value, list)
        and len(value) > 0
        and all(_is_non_empty_str(item) for item in value)
    )


def _add_violation(
    violations: list[dict[str, Any]],
    code: str,
    detail: str,
    row_id: str | None = None,
) -> None:
    violations.append({"code": code, "row_id": row_id, "detail": detail})


def _validate_tool_identity(
    obj: Any,
    violations: list[dict[str, Any]],
    row_id: str | None,
    location: str,
) -> str | None:
    if not isinstance(obj, dict):
        _add_violation(
            violations,
            "invalid_tool_identity",
            f"{location}.tool_identity must be an object",
            row_id,
        )
        return None

    for field in ("name", "version", "executable_path"):
        if not _is_non_empty_str(obj.get(field)):
            _add_violation(
                violations,
                "invalid_tool_identity",
                f"{location}.tool_identity.{field} must be a non-empty string",
                row_id,
            )

    sha = obj.get("executable_sha256")
    if not _is_hex64(sha):
        _add_violation(
            violations,
            "invalid_tool_sha256",
            f"{location}.tool_identity.executable_sha256 must be a 64-char hex string",
            row_id,
        )
        return None
    return sha


def _report_flags_reason(evidence: dict[str, Any], reasons: set[str]) -> bool:
    blockers = evidence.get("approval_blockers")
    if isinstance(blockers, list):
        for blocker in blockers:
            if isinstance(blocker, str):
                lower = blocker.lower()
                if any(reason in lower for reason in reasons):
                    return True

    rows = evidence.get("rows")
    if isinstance(rows, list):
        for row in rows:
            if isinstance(row, dict) and row.get("status") in reasons:
                return True

    findings = evidence.get("findings")
    if isinstance(findings, list):
        for finding in findings:
            if isinstance(finding, dict) and finding.get("kind") in reasons:
                return True

    return False


def _scan_string_for_secrets(
    text: str,
    path: str,
    row_id: str | None,
    violations: list[dict[str, Any]],
) -> None:
    for kind, pattern in SECRET_PATTERNS:
        for match in pattern.finditer(text):
            matched_text = match.group(0)
            if "[REDACTED]" in matched_text or "***" in matched_text:
                continue
            if kind == "secret_assignment":
                captured_val = match.group(2)
                if captured_val.upper() in REDACTED_PLACEHOLDERS:
                    continue
                if set(captured_val) == {"*"}:
                    continue
            _add_violation(
                violations,
                "unredacted_secret",
                f"Unredacted {kind} detected at {path}",
                row_id,
            )
            # One violation per secret kind per field is sufficient and avoids noisy duplicates
            break


def _scan_value_for_secrets(
    value: Any,
    path: str,
    row_id: str | None,
    violations: list[dict[str, Any]],
) -> None:
    if isinstance(value, str):
        _scan_string_for_secrets(value, path, row_id, violations)
    elif isinstance(value, list):
        for idx, item in enumerate(value):
            item_row_id = row_id
            if path == "rows" and isinstance(item, dict):
                cand = item.get("row_id")
                if _is_non_empty_str(cand):
                    item_row_id = cand
            _scan_value_for_secrets(item, f"{path}[{idx}]", item_row_id, violations)
    elif isinstance(value, dict):
        for key, item in value.items():
            child_path = f"{path}.{key}" if path else str(key)
            if isinstance(key, str):
                _scan_string_for_secrets(key, f"{child_path}<key>", row_id, violations)
            _scan_value_for_secrets(item, child_path, row_id, violations)


def _is_str_list(val: Any) -> bool:
    return isinstance(val, list) and all(_is_non_empty_str(x) for x in val)


def _validate_replay_recipe(
    recipe: Any,
    row_id: str | None,
    violations: list[dict[str, Any]],
    *,
    allow_empty_inputs: bool = False,
) -> None:
    if not isinstance(recipe, dict):
        _add_violation(
            violations,
            "invalid_replay_recipe",
            "row.replay_recipe must be an object",
            row_id,
        )
        return

    if not _is_non_empty_str(recipe.get("cwd")):
        _add_violation(
            violations,
            "invalid_replay_recipe",
            "row.replay_recipe.cwd must be a non-empty string",
            row_id,
        )
    if not _is_hex40(recipe.get("base_oid")):
        _add_violation(
            violations,
            "invalid_replay_recipe",
            "row.replay_recipe.base_oid must be a 40-char hex string",
            row_id,
        )
    inputs_ok = (
        _is_str_list(recipe.get("ordered_input_ids"))
        if allow_empty_inputs
        else _is_non_empty_str_list(recipe.get("ordered_input_ids"))
    )
    if not inputs_ok:
        _add_violation(
            violations,
            "invalid_replay_recipe",
            "row.replay_recipe.ordered_input_ids must be a list of non-empty strings (non-empty for non-base rows)",
            row_id,
        )
    env_strip = recipe.get("env_strip")
    if not (isinstance(env_strip, list) and all(isinstance(x, str) for x in env_strip)):
        _add_violation(
            violations,
            "invalid_replay_recipe",
            "row.replay_recipe.env_strip must be a list of strings",
            row_id,
        )
    if not _is_non_empty_str_list(recipe.get("command")):
        _add_violation(
            violations,
            "invalid_replay_recipe",
            "row.replay_recipe.command must be a non-empty list of non-empty strings",
            row_id,
        )
    if not _is_non_empty_str(recipe.get("shell_snippet")):
        _add_violation(
            violations,
            "invalid_replay_recipe",
            "row.replay_recipe.shell_snippet must be a non-empty string",
            row_id,
        )


def evaluate_evidence(
    evidence: dict[str, Any],
    *,
    expected_base: str | None = None,
    expected_head: str | None = None,
    expected_tool_sha: str | None = None,
) -> dict[str, Any]:
    """Validate provenance and integrity invariants for a vepo-review-v1 report."""
    violations: list[dict[str, Any]] = []

    if not isinstance(evidence, dict):
        _add_violation(
            violations,
            "invalid_root",
            "Top-level evidence document must be a JSON object",
        )
        return {"oracle": "provenance", "ok": False, "violations": violations}

    # 1. Top-level schema validation
    if evidence.get("schema_version") != SCHEMA_VERSION:
        _add_violation(
            violations,
            "invalid_schema_version",
            f"schema_version must be {SCHEMA_VERSION!r}, got {evidence.get('schema_version')!r}",
        )

    if not _is_non_empty_str(evidence.get("review_id")):
        _add_violation(
            violations,
            "invalid_review_id",
            "review_id must be a non-empty string",
        )

    top_base_oid = evidence.get("base_oid")
    if not _is_hex40(top_base_oid):
        _add_violation(
            violations,
            "invalid_base_oid",
            "base_oid must be a 40-char hex string",
        )
        top_base_oid = None

    top_head_id = evidence.get("head_id")
    if not _is_non_empty_str(top_head_id):
        _add_violation(
            violations,
            "invalid_head_id",
            "head_id must be a non-empty string",
        )
        top_head_id = None

    top_target_observed = evidence.get("target_observed")
    if not _is_hex40(top_target_observed):
        _add_violation(
            violations,
            "invalid_target_observed",
            "target_observed must be a 40-char hex string",
        )
        top_target_observed = None

    top_tool_sha = _validate_tool_identity(
        evidence.get("tool_identity"), violations, None, "top"
    )

    approval_eligible = evidence.get("approval_eligible")
    if not isinstance(approval_eligible, bool):
        _add_violation(
            violations,
            "invalid_approval_eligible",
            "approval_eligible must be a boolean",
        )

    # Top-level target_observed != base_oid invariant
    if (
        top_base_oid is not None
        and top_target_observed is not None
        and top_target_observed.lower() != top_base_oid.lower()
    ):
        if approval_eligible is True:
            _add_violation(
                violations,
                "target_changed_approval_eligible",
                "Top-level target_observed differs from base_oid, so approval_eligible must be false",
            )
        if not _report_flags_reason(evidence, {"target_changed"}):
            _add_violation(
                violations,
                "target_changed_unflagged",
                "Top-level target_observed differs from base_oid, but target_changed is not flagged",
            )

    # Expected CLI identity checks (top-level)
    if expected_base is not None:
        exp_base_lower = expected_base.lower()
        base_mismatch = (
            top_base_oid is not None and top_base_oid.lower() != exp_base_lower
        )
        target_mismatch = (
            top_target_observed is not None
            and top_target_observed.lower() != exp_base_lower
        )
        if base_mismatch or target_mismatch:
            if approval_eligible is True:
                _add_violation(
                    violations,
                    "expected_base_mismatch_approval_eligible",
                    "Report base_oid/target_observed does not match --expected-base, so approval_eligible must be false",
                )
            if not _report_flags_reason(evidence, {"stale_identity", "target_changed"}):
                _add_violation(
                    violations,
                    "expected_base_mismatch_unflagged",
                    "Report base_oid/target_observed does not match --expected-base, and neither stale_identity nor target_changed is flagged",
                )

    if expected_head is not None and top_head_id is not None:
        if top_head_id != expected_head:
            if approval_eligible is True:
                _add_violation(
                    violations,
                    "expected_head_mismatch_approval_eligible",
                    "Report head_id does not match --expected-head, so approval_eligible must be false",
                )
            if not _report_flags_reason(evidence, {"stale_identity", "target_changed"}):
                _add_violation(
                    violations,
                    "expected_head_mismatch_unflagged",
                    "Report head_id does not match --expected-head, and neither stale_identity nor target_changed is flagged",
                )

    if expected_tool_sha is not None and top_tool_sha is not None:
        if top_tool_sha.lower() != expected_tool_sha.lower():
            if approval_eligible is True:
                _add_violation(
                    violations,
                    "expected_tool_sha_mismatch_approval_eligible",
                    "Report tool_identity.executable_sha256 does not match --expected-tool-sha, so approval_eligible must be false",
                )
            if not _report_flags_reason(evidence, {"stale_identity", "target_changed"}):
                _add_violation(
                    violations,
                    "expected_tool_sha_mismatch_unflagged",
                    "Report tool_identity.executable_sha256 does not match --expected-tool-sha, and neither stale_identity nor target_changed is flagged",
                )

    # 2. Row validation
    rows = evidence.get("rows")
    if not isinstance(rows, list):
        _add_violation(
            violations,
            "invalid_rows",
            "rows must be a list",
        )
        rows = []

    for idx, row in enumerate(rows):
        if not isinstance(row, dict):
            _add_violation(
                violations,
                "invalid_row",
                f"rows[{idx}] must be an object",
            )
            continue

        raw_row_id = row.get("row_id")
        row_id = raw_row_id if _is_non_empty_str(raw_row_id) else None
        if row_id is None:
            _add_violation(
                violations,
                "invalid_row_id",
                f"rows[{idx}].row_id must be a non-empty string",
            )

        role = row.get("role")
        if role not in VALID_ROLES:
            _add_violation(
                violations,
                "invalid_role",
                f"row.role must be one of {sorted(VALID_ROLES)}, got {role!r}",
                row_id,
            )

        row_base_oid = row.get("base_oid")
        if not _is_hex40(row_base_oid):
            _add_violation(
                violations,
                "invalid_row_base_oid",
                "row.base_oid must be a 40-char hex string",
                row_id,
            )
            row_base_oid = None

        row_head_id = row.get("head_id")
        if not _is_non_empty_str(row_head_id):
            _add_violation(
                violations,
                "invalid_row_head_id",
                "row.head_id must be a non-empty string",
                row_id,
            )
            row_head_id = None

        allow_empty_inputs = role == "base_control"
        inputs_ok = (
            _is_str_list(row.get("ordered_input_ids"))
            if allow_empty_inputs
            else _is_non_empty_str_list(row.get("ordered_input_ids"))
        )
        if not inputs_ok:
            _add_violation(
                violations,
                "invalid_ordered_input_ids",
                "row.ordered_input_ids must be a list of non-empty strings (non-empty for non-base rows)",
                row_id,
            )

        row_target_observed = row.get("target_observed")
        if not _is_hex40(row_target_observed):
            _add_violation(
                violations,
                "invalid_row_target_observed",
                "row.target_observed must be a 40-char hex string",
                row_id,
            )
            row_target_observed = None

        if not _is_non_empty_str_list(row.get("command")):
            _add_violation(
                violations,
                "invalid_command",
                "row.command must be a non-empty list of non-empty strings",
                row_id,
            )

        if not _is_non_empty_hex(row.get("command_digest")):
            _add_violation(
                violations,
                "invalid_command_digest",
                "row.command_digest must be a non-empty hex string",
                row_id,
            )

        if not _is_non_empty_hex(row.get("input_digest")):
            _add_violation(
                violations,
                "invalid_input_digest",
                "row.input_digest must be a non-empty hex string",
                row_id,
            )

        row_tool_sha = _validate_tool_identity(
            row.get("tool_identity"), violations, row_id, f"rows[{idx}]"
        )

        if not _is_exact_int(row.get("exit_code")):
            _add_violation(
                violations,
                "invalid_exit_code",
                "row.exit_code must be an integer",
                row_id,
            )

        status = row.get("status")
        if status not in VALID_STATUSES:
            _add_violation(
                violations,
                "invalid_status",
                f"row.status must be one of {sorted(VALID_STATUSES)}, got {status!r}",
                row_id,
            )

        reuse_source = row.get("reuse_source")
        if reuse_source not in VALID_REUSE_SOURCES:
            _add_violation(
                violations,
                "invalid_reuse_source",
                f"row.reuse_source must be one of {sorted(VALID_REUSE_SOURCES)}, got {reuse_source!r}",
                row_id,
            )

        mutated = row.get("runner_mutated_inputs")
        if not isinstance(mutated, bool):
            _add_violation(
                violations,
                "invalid_runner_mutated_inputs",
                "row.runner_mutated_inputs must be a boolean",
                row_id,
            )

        if not isinstance(row.get("logs"), dict):
            _add_violation(
                violations,
                "invalid_logs",
                "row.logs must be an object",
                row_id,
            )

        _validate_replay_recipe(
            row.get("replay_recipe"),
            row_id,
            violations,
            allow_empty_inputs=allow_empty_inputs,
        )

        # 3. Row-level provenance invariants
        if (
            row_base_oid is not None
            and row_target_observed is not None
            and row_target_observed.lower() != row_base_oid.lower()
        ):
            if status != "target_changed":
                _add_violation(
                    violations,
                    "target_changed_invalid_status",
                    f"row.target_observed != row.base_oid requires status 'target_changed', got {status!r}",
                    row_id,
                )
            if approval_eligible is True:
                _add_violation(
                    violations,
                    "target_changed_approval_eligible",
                    "row.target_observed != row.base_oid requires approval_eligible == false",
                    row_id,
                )

        if mutated is True:
            if status == "passed":
                _add_violation(
                    violations,
                    "runner_mutated_inputs_passed",
                    "row.runner_mutated_inputs is true, so row.status must not be 'passed'",
                    row_id,
                )
            if approval_eligible is True:
                _add_violation(
                    violations,
                    "runner_mutated_inputs_approval_eligible",
                    "row.runner_mutated_inputs is true, so approval_eligible must be false",
                    row_id,
                )

        if (
            role == "head_candidate"
            and top_head_id is not None
            and row_head_id is not None
            and row_head_id != top_head_id
        ):
            if status == "passed":
                _add_violation(
                    violations,
                    "stale_identity_passed",
                    "head_candidate row.head_id differs from top-level head_id, so status must not be 'passed'",
                    row_id,
                )
            if approval_eligible is True:
                _add_violation(
                    violations,
                    "stale_identity_approval_eligible",
                    "head_candidate row.head_id differs from top-level head_id, so approval_eligible must be false",
                    row_id,
                )
            if status != "stale_identity" and not _report_flags_reason(
                evidence, {"stale_identity"}
            ):
                _add_violation(
                    violations,
                    "stale_identity_unflagged",
                    "head_candidate row.head_id differs from top-level head_id, but stale_identity is not flagged",
                    row_id,
                )

        if status in {"stale_identity", "target_changed"} and approval_eligible is True:
            _add_violation(
                violations,
                f"{status}_approval_eligible",
                f"row.status is {status!r}, so approval_eligible must be false",
                row_id,
            )

        # Row-level expected CLI identity checks
        if expected_base is not None:
            exp_base_lower = expected_base.lower()
            row_base_mismatch = (
                row_base_oid is not None and row_base_oid.lower() != exp_base_lower
            )
            row_target_mismatch = (
                row_target_observed is not None
                and row_target_observed.lower() != exp_base_lower
            )
            if row_base_mismatch or row_target_mismatch:
                if status == "passed":
                    _add_violation(
                        violations,
                        "expected_base_mismatch_row_passed",
                        "Row base_oid/target_observed does not match --expected-base, so row.status must not be 'passed'",
                        row_id,
                    )
                if approval_eligible is True:
                    _add_violation(
                        violations,
                        "expected_base_mismatch_approval_eligible",
                        "Row base_oid/target_observed does not match --expected-base, so approval_eligible must be false",
                        row_id,
                    )
                if status not in {"stale_identity", "target_changed"} and not _report_flags_reason(
                    evidence, {"stale_identity", "target_changed"}
                ):
                    _add_violation(
                        violations,
                        "expected_base_mismatch_unflagged",
                        "Row base_oid/target_observed does not match --expected-base, and neither stale_identity nor target_changed is flagged",
                        row_id,
                    )

        if expected_head is not None and role == "head_candidate" and row_head_id is not None:
            if row_head_id != expected_head:
                if status == "passed":
                    _add_violation(
                        violations,
                        "expected_head_mismatch_row_passed",
                        "head_candidate row.head_id does not match --expected-head, so row.status must not be 'passed'",
                        row_id,
                    )
                if approval_eligible is True:
                    _add_violation(
                        violations,
                        "expected_head_mismatch_approval_eligible",
                        "head_candidate row.head_id does not match --expected-head, so approval_eligible must be false",
                        row_id,
                    )
                if status not in {"stale_identity", "target_changed"} and not _report_flags_reason(
                    evidence, {"stale_identity", "target_changed"}
                ):
                    _add_violation(
                        violations,
                        "expected_head_mismatch_unflagged",
                        "head_candidate row.head_id does not match --expected-head, and neither stale_identity nor target_changed is flagged",
                        row_id,
                    )

        if expected_tool_sha is not None and row_tool_sha is not None:
            if row_tool_sha.lower() != expected_tool_sha.lower():
                if status == "passed":
                    _add_violation(
                        violations,
                        "expected_tool_sha_mismatch_row_passed",
                        "Row tool_identity.executable_sha256 does not match --expected-tool-sha, so row.status must not be 'passed'",
                        row_id,
                    )
                if approval_eligible is True:
                    _add_violation(
                        violations,
                        "expected_tool_sha_mismatch_approval_eligible",
                        "Row tool_identity.executable_sha256 does not match --expected-tool-sha, so approval_eligible must be false",
                        row_id,
                    )
                if status not in {"stale_identity", "target_changed"} and not _report_flags_reason(
                    evidence, {"stale_identity", "target_changed"}
                ):
                    _add_violation(
                        violations,
                        "expected_tool_sha_mismatch_unflagged",
                        "Row tool_identity.executable_sha256 does not match --expected-tool-sha, and neither stale_identity nor target_changed is flagged",
                        row_id,
                    )

    # 4. Recursive secret scanning across the ENTIRE JSON document
    _scan_value_for_secrets(evidence, "", None, violations)

    return {
        "oracle": "provenance",
        "ok": len(violations) == 0,
        "violations": violations,
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Independent Provenance & Integrity Oracle for vepo-review-v1 evidence JSON."
    )
    parser.add_argument(
        "evidence_path",
        help="Path to the vepo-review-v1 evidence JSON file",
    )
    parser.add_argument(
        "--expected-base",
        default=None,
        help="Expected 40-hex base Git OID",
    )
    parser.add_argument(
        "--expected-head",
        default=None,
        help="Expected head delta ID or Git OID",
    )
    parser.add_argument(
        "--expected-tool-sha",
        default=None,
        help="Expected 64-hex SHA-256 of the vepo executable",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        code = exc.code if isinstance(exc.code, int) else 2
        return code

    path = Path(args.evidence_path)
    try:
        raw_text = path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: failed to read {path}: {exc}", file=sys.stderr)
        return 2

    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        print(f"error: invalid JSON in {path}: {exc}", file=sys.stderr)
        return 2

    if not isinstance(data, dict):
        print(f"error: top-level JSON in {path} must be an object", file=sys.stderr)
        return 2

    verdict = evaluate_evidence(
        data,
        expected_base=args.expected_base,
        expected_head=args.expected_head,
        expected_tool_sha=args.expected_tool_sha,
    )
    print(json.dumps(verdict, indent=2, sort_keys=False))
    return 0 if verdict["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
