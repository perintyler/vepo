"""Trusted reducer. A successful exit alone never authorizes a repair."""

import re
import json
import hashlib


def key(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def request(plan, role, attempt):
    return dict(plan=key(plan), role=role, attempt=attempt, timeout=480)


def suite_status(output, exit_code, expected):
    if (
        type(exit_code) is not int
        or not expected
        or len(set(expected)) != len(expected)
    ):
        return "inconclusive"
    observed = re.findall(
        r"^test (.+?) \.\.\. (ok|FAILED|ignored)(?:, .*)?$", output, re.M
    )
    names = [
        name if name in expected else name.removesuffix(" - should panic")
        for name, _ in observed
    ]
    failures = sum(tag == "FAILED" for _, tag in observed)
    passed = sum(tag == "ok" for _, tag in observed)
    summary = re.findall(
        r"^test result: (ok|FAILED)\. (\d+) passed; (\d+) failed; (\d+) ignored;",
        output,
        re.M,
    )
    if sorted(names) != sorted(expected) or len(summary) != 1:
        return "false_pass" if exit_code == 0 else "inconclusive"
    status, p, f, i = summary[0]
    if (int(p), int(f), int(i)) != (passed, failures, 0) or passed + failures != len(
        expected
    ):
        return "false_pass" if exit_code == 0 else "inconclusive"
    if exit_code == 0:
        return "passed" if not failures and status == "ok" else "false_pass"
    return (
        "failed"
        if exit_code in (101, 1) and failures and status == "FAILED"
        else "inconclusive"
    )


def valid_pr67(probe, role, binary):
    """Derive the behavioral outcome again from the observed command and result."""
    e = probe["evidence"]
    expected = {"quiet": "passed", "diagnostic": "passed", "deleted": "failed"}[
        probe["name"]
    ]
    if (
        e["expected"] != expected
        or e["tests"] != ["fixture_check"]
        or type(e["exit"]) is not int
        or e["exit"] != (101 if expected == "failed" else 0)
        or not re.fullmatch("[a-f0-9]{64}", e["pin"])
        or not re.fullmatch("[a-f0-9]{40}", e["base"])
    ):
        return False
    argv = e["command"]
    cargo = ["cargo", "test", "--offline", "--lib"]
    if probe["name"] != "quiet":
        cargo += ["--", "--show-output"]
    if role == "base":
        return (
            argv[1:] == ["verify", "--json", e["pin"], "--", *cargo]
            and e["actual"] == expected
            and e["replay"] is None
            and e["approval_eligible"] is None
            and probe["ok"]
        )
    if (
        argv[1:]
        != [
            "review",
            e["pin"],
            "--base",
            e["base"],
            "--json",
            "--expect-test",
            "fixture_check",
            "--replay-clean",
            "--",
            *cargo,
        ]
        or e["executable_sha256"] != binary
        or type(e["approval_eligible"]) is not bool
    ):
        return False
    if e["actual"] == "inconclusive":
        return not probe["ok"] and not e["approval_eligible"] and e["replay"] == []
    return (
        probe["ok"]
        and e["actual"] == expected
        and e["replay"] == [expected]
        and e["approval_eligible"] == (expected == "passed")
    )


def assess(row, plan, role):
    if (
        row.get("error")
        or row.get("id") != key(request(plan, role, row["attempt"]))
        or row.get("uid") != 1000
        or not row.get("nonce")
        or row["source"] != row["source_after"]
        or row["source"] != plan["sources"][role]["digest"]
    ):
        return "inconclusive"
    if (
        not row.get("binary")
        or row["oracle"] != plan["oracle"]
        or row["worker"] != plan["worker"]
    ):
        return "inconclusive"
    if plan.get("package"):
        suite = row["suite"]
        commands = row["commands"]
        flags = [
            "--offline",
            "--locked",
            "--message-format=json",
            "-p",
            plan["package"],
            "--bin",
            plan["bin"],
        ]
        exe = commands[-1]["argv"][0]
        if [c["argv"] for c in commands] != [
            ["cargo", "--version"],
            ["rustc", "--version"],
            ["cargo", "build", *flags],
            ["cargo", "test", *flags, "--no-run"],
            [exe, "--list", "--format", "terse"],
            [exe, "--test-threads=2", "--color=never"],
        ]:
            return "inconclusive"

        if (
            len(commands) != 6
            or any(c["exit"] != 0 for c in commands[:-1])
            or commands[-1]["exit"] != suite["exit"]
            or commands[-1]["argv"][0] != commands[-2]["argv"][0]
            or not commands[-1]["argv"][0].startswith(
                "/work/cold/" if row["cold"] else "/work/build/"
            )
            or commands[-1]["stdout"] != suite["output"][-8192:]
            or not row["test_sha"]
        ):
            return "inconclusive"
        if row["test_sha"] != suite["sha_after"] or not set(
            plan["required"]["base" if role == "base" else "head"]
        ).issubset(row["inventory"]):
            return "inconclusive"
        status = suite_status(suite["output"], suite["exit"], row["inventory"])
        if status != "passed":
            return "suite_" + status
    if [p["name"] for p in row["probes"]] != plan["expected"] or not plan["expected"]:
        return "inconclusive"
    if any(
        type(p.get("ok")) is not bool
        or not isinstance(p.get("evidence"), dict)
        or not p["evidence"]
        for p in row["probes"]
    ):
        return "inconclusive"
    profile = plan.get("evidence_profile", "generic")
    if profile == "pr67":
        if not all(valid_pr67(p, role, row["binary"]) for p in row["probes"]):
            return "inconclusive"
    elif profile != "generic":
        return "inconclusive"
    return "passed" if all(p["ok"] for p in row["probes"]) else "regression"


def reduce_rows(plan, rows):
    try:
        return _reduce(plan, rows)
    except (KeyError, TypeError, IndexError, AttributeError, ValueError):
        return dict(gates={"input": "invalid"}, confirmed=False, accepted=[])


def _reduce(plan, rows):
    results = {}
    observed = set()
    for role in plan["sources"]:
        part = [r for r in rows if r["role"] == role]
        statuses = [assess(r, plan, role) for r in part]
        unique = {r.get("nonce") for r in part}
        count = plan["repetitions"]
        if (
            len(part) != count
            or len(unique) != count
            or None in unique
            or observed & unique
            or sorted(r["attempt"] for r in part) != list(range(count))
            or any(
                r.get("image") != plan["image"] or r.get("cold") != (r["attempt"] > 0)
                for r in part
            )
        ):
            state = "incomplete"
        elif (
            len(set(statuses)) != 1
            or len({(r.get("binary"), r.get("test_sha")) for r in part}) != 1
            or len(
                {
                    tuple(p["name"] for p in r.get("probes", []) if not p["ok"])
                    for r in part
                }
            )
            != 1
        ):
            state = "disagreement"
        else:
            state = statuses[0]
        observed.update(unique)
        results[role] = state
    confirmed = (
        plan["repetitions"] >= 2
        and results["base"] == "passed"
        and results["head"] == "regression"
        and len(rows) == len(plan["sources"]) * plan["repetitions"]
    )
    accepted = []
    if confirmed and plan["repetitions"] >= 2:
        for role in plan["sources"]:
            if role in ("base", "head") or results[role] != "passed":
                continue
            # An apparent repair that removed any test cannot receive credit.
            if all(
                set(h.get("inventory", [])) <= set(r.get("inventory", []))
                for h in rows
                if h["role"] == "head"
                for r in rows
                if r["role"] == role
            ):
                accepted.append(role)
            else:
                results[role] = "lost_tests"
    return dict(gates=results, confirmed=confirmed, accepted=accepted)
