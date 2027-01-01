"""Probe combinations of changes and mixed-version compatibility in temporary repos.

Run with python3 research/delta_experiments.py. Requires Python 3.9+, Git and vepo.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from itertools import combinations
from pathlib import Path

if not __debug__:
    raise SystemExit("Run these probes without optimized Python so all assertions execute")

BASE = """\
def write(cents):
    return {"total": cents}

def read(message):
    return message.get("total", 0)
"""
VERSIONS = ("old", "prepare", "activate", "new")
CASES = [0, 125, 126, 5000]


def fixture(root, vepo, files):
    repo = root / "repo"
    repo.mkdir()
    # Even when invoked from a leased Slot, use only this temporary repo and pool.
    env = {
        "HOME": str(root),
        "PATH": os.environ["PATH"],
        "TMPDIR": str(root),
        "GIT_CONFIG_NOSYSTEM": "1",
        # Export invokes Git again after fixture setup, including on clean CI workers.
        "GIT_AUTHOR_NAME": "Fixture",
        "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
        "GIT_COMMITTER_NAME": "Fixture",
        "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
        "VEPO_EVENTS": "off",
        "VEPO_SKELETON_DIR": str(root / "slots"),
        "VEPO_CACHE_DIR": str(root / "cache"),
        "VEPO_INDEX_DIR": str(root / "index"),
        "VEPO_DEP_CACHE_DIR": str(root / "deps"),
    }

    def run(*args):
        return subprocess.check_output(
            args, cwd=repo, env=env, text=True, stderr=subprocess.PIPE
        ).strip()

    def cli(*args):
        return run(vepo, *args)

    run("git", "init", "-q")
    for name, source in files.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(source)
    run("git", "add", *files)
    run("git", "commit", "-qm", "fixture")
    cli("init")
    cli("new", "old")

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=repo, env=env).decode("utf-8")

    cli.git = git
    return cli


def pins(cli):
    """Read all current IDs together. All fixtures use a single Git base."""
    status = json.loads(cli("status", "--json"))
    if any(row["base_oid"] != status["head"] for row in status["deltas"]):
        raise ValueError("Unexpected change of base")
    return {row["name"]: row["id"] for row in status["deltas"]}


def verify(cli, ids, check):
    """Check immutable inputs without creating any proposal ref."""
    if not check or not ids:
        raise ValueError("Explicit inputs and command required")
    try:
        output = cli("verify", *ids, "--json", "--", *check)
        status = 0
    except subprocess.CalledProcessError as error:
        if error.returncode == 2 and "structural conflict(s) detected" in error.stderr:
            return "conflict"
        if error.returncode != 17 or not error.output:
            raise
        status, output = error.returncode, error.output
    verdict = json.loads(output)
    expected = "failed" if status else "passed"
    if (
        verdict["pinned_delta_ids"] != list(ids)
        or verdict["command"] != list(check)
        or verdict["exit_code"] != status
        or verdict["verdict"] != expected
        or verdict["runner_mutated_inputs"]
        or verdict["inconclusive_reason"]
    ):
        raise ValueError("Inconclusive or mismatched verdict")
    return expected


def complementary_changes(root, vepo):
    cli = fixture(
        root,
        vepo,
        {
            "provider.py": "def lookup(): return 11\n",
            "caller.py": "import provider\ndef current(): return provider.lookup()\n",
            "tax.py": "RATE = 4\n",
            "check.py": """\
import caller, tax
try:
    value = caller.current()
except AttributeError:
    raise SystemExit(17)
if value != 11 or tax.RATE != 4:
    raise SystemExit(17)
""",
        },
    )
    edits = {
        "P": ("provider.py", "lookup", "find"),
        "C": ("caller.py", "lookup", "find"),
        "X": ("tax.py", "4", "5"),
    }
    for name, (path, before, after) in edits.items():
        cli("fork", "old", name)
        cli("edit", name, path, "--replace", before, "--with", after)

    check = ("--", sys.executable, "-B", "check.py")
    try:
        report = cli("queue", "--json", *edits, *check)
    except subprocess.CalledProcessError as error:
        if error.returncode != 1:
            raise
        report = error.output
    result = json.loads(report)
    print("Queue accepted:", result["accepted"], "Failed solo:", result["solo_failed"])

    # Exhaustive reference answer for three Deltas. Do not scale this loop up.
    passing = []
    frozen = pins(cli)
    for size in range(len(edits) + 1):
        for group in combinations(edits, size):
            ids = [frozen[name] for name in (group or ("old",))]
            if verify(cli, ids, check[1:]) == "passed":
                passing.append("".join(group) or "old")
    print("Passing combinations:", passing)
    if passing != ["old", "PC"]:
        raise SystemExit("Unexpected subset results")


class Inconclusive(Exception):
    """The probe has insufficient evidence to classify a result."""


def typed(value):
    # JSON values only. In particular, true, 1 and 1.0 are distinct.
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))


def interaction_inputs(inputs, observe):
    for value in inputs:
        first = tuple(observe(value))
        if len(first) != 4 or typed(first) != typed(tuple(observe(value))):
            raise Inconclusive("Missing or inconsistent observations")
        base, a, b, combined = map(typed, first)
        if base == a == b and base != combined:
            yield value, first


def observe_quantity(cli, versions, value):
    # Never import a test module or reuse state from another input.
    script = (
        "import quantity, json, sys; "
        "print(json.dumps(quantity.quantity(json.loads(sys.argv[1])), allow_nan=False))"
    )
    try:
        return [
            json.loads(
                cli(
                    "run",
                    ref,
                    "--no-capture",
                    "--",
                    sys.executable,
                    "-B",
                    "-c",
                    script,
                    typed(value),
                )
            )
            for ref in versions
        ]
    except (subprocess.CalledProcessError, ValueError) as error:
        raise Inconclusive("Observation failed") from error


def validate_replay(report, base, implementations, example, read_log):
    """Require independent evidence from the example, even if candidates add tests."""
    if report.get("pinned_base_oid") != base:
        raise Inconclusive("Wrong Git base")
    # compare adds its own synthetic baseline. Replay a known, immutable baseline too.
    expected = {digest: name for name, digest in implementations.items()}
    if (
        set(implementations) != {"base", "A", "B", "AB"}
        or len(expected) != 4
        or example in expected
        or report.get("candidates")
        != [{"ref_name": digest, "delta_id": digest} for digest in implementations.values()]
    ):
        raise Inconclusive("Wrong implementation set")
    rows = []
    for row in report.get("matrix", []):
        if row.get("test_source_delta_id") == example or row.get("test_source_ref") == example:
            if row.get("test_source_delta_id") != example or row.get("test_source_ref") != example:
                raise Inconclusive("Wrong test source")
            rows.append(row)
    if len(rows) != 5 or {r.get("impl_ref") for r in rows} != {"base", *expected}:
        raise Inconclusive("Missing or duplicate independent test results")
    exits = {}
    seen_logs = set()
    for row in rows:
        ref = row["impl_ref"]
        digest = row.get("impl_delta_id")
        if ref == "base":
            if (
                not isinstance(digest, str)
                or not re.fullmatch("[0-9a-f]{64}", digest)
                or digest in expected
                or digest == example
            ):
                raise Inconclusive("Invalid synthetic baseline")
        elif digest != ref:
            raise Inconclusive("Wrong implementation")
        failed = expected.get(ref) == "AB"
        witness = "quantity.missing=" + typed(None if failed else 10) + "\n"
        log_id = row.get("log_id")
        if (
            type(row.get("exit_code")) is not int
            or row["exit_code"] != (17 if failed else 0)
            or row.get("outcome") != ("nonzero_exit" if failed else "pass")
            or not isinstance(log_id, str)
            or not log_id
            or log_id in seen_logs
        ):
            raise Inconclusive("Unexpected replay outcome or reused log")
        seen_logs.add(log_id)
        try:
            log = read_log(log_id)
        except (subprocess.CalledProcessError, ValueError, KeyError) as error:
            raise Inconclusive("Cannot retrieve log") from error
        if (
            not isinstance(log, dict)
            or log.get("log_id") != log_id
            or log.get("eof") is not True
            or log.get("next_offset") != len(witness)
            or log.get("chunk") != witness
        ):
            raise Inconclusive("Missing or unrelated assertion")
        if ref != "base":
            exits[expected[ref]] = row["exit_code"]
    return exits


def interaction(root, vepo):
    cli = fixture(
        root,
        vepo,
        {
            "quantity.py": """\
def normalize(value):
    return 0 if value is None else value

def default(value):
    return value or 10

def quantity(value):
    return default(normalize(value))
""",
            "test_quantity.py": """\
from quantity import quantity
for value, expected in [(0, 10), (1, 1)]:
    if quantity(value) != expected:
        raise SystemExit(17)
""",
            "test_missing.py": "# independent case\n",
        },
    )
    cli("fork", "old", "A")
    cli("edit", "A", "quantity.py", "--replace", "0 if value is None else value", "--with", "value")
    cli("fork", "old", "B")
    cli(
        "edit",
        "B",
        "quantity.py",
        "--replace",
        "value or 10",
        "--with",
        "10 if value == 0 else value",
    )
    cli("compose", "A", "B", "--as", "AB", "--fail-on-conflict")
    frozen = pins(cli)
    base = cli.git("rev-parse", "HEAD").strip()
    impl = {"base": frozen["old"], **{name: frozen[name] for name in ("A", "B", "AB")}}
    versions = list(impl.values())
    for version in versions:
        cli("run", version, "--no-capture", "--", sys.executable, "-B", "test_quantity.py")
    found = list(interaction_inputs([0, 1, 2, None], lambda x: observe_quantity(cli, versions, x)))
    if typed(found) != typed([(None, (10, 10, 10, None))]):
        raise Inconclusive("Unexpected quantity interaction")
    # The independent requirement for this fixture is an integer default of 10.
    cli("fork", frozen["old"], "example")
    cli(
        "edit",
        "example",
        "test_missing.py",
        "--replace",
        "# independent case",
        "--with",
        """import json
from quantity import quantity
actual = quantity(None)
print("quantity.missing=" + json.dumps(actual))
if type(actual) is not int or actual != 10:
    raise SystemExit(17)""",
    )
    example = pins(cli)["example"]
    report = json.loads(
        cli(
            "compare",
            *impl.values(),
            "--cross-test",
            "--test-from",
            example,
            "--json",
            "--",
            sys.executable,
            "-B",
            "test_missing.py",
        )
    )

    def read_log(log_id):
        return json.loads(cli("logs", log_id, "--stream", "stdout", "--json"))

    exits = validate_replay(report, base, impl, example, read_log)
    print("Independent test", example[:12], exits)
    return report, base, impl, example, read_log


def observe_versions(cli, versions, cases):
    """Run each serialization and each delivery in a fresh process."""
    script = """import invoice, json, sys
try:
    value = getattr(invoice, sys.argv[1])(json.loads(sys.argv[2]))
except Exception as error:
    result = ["exception", type(error).__name__]
else:
    result = ["ok", value]
print(json.dumps(result, allow_nan=False))
"""

    def probe(ref, operation, data):
        try:
            result = json.loads(
                cli(
                    "run",
                    ref,
                    "--no-capture",
                    "--",
                    sys.executable,
                    "-B",
                    "-c",
                    script,
                    operation,
                    typed(data),
                )
            )
            if isinstance(result, list) and len(result) == 2 and result[0] in ("ok", "exception"):
                typed(result)
                return result
        except (subprocess.CalledProcessError, ValueError):
            pass
        return "unknown", None

    def deliver(reader, samples):
        if not samples:
            return "unknown", None
        for expected, (status, sent) in samples:
            if status == "exception":
                return "write exception", (expected, None, sent)
            if status != "ok":
                return "unknown", None
            status, received = probe(reader, "read", sent)
            if status == "exception":
                return "read exception", (expected, sent, received)
            if status != "ok":
                return "unknown", (expected, sent, None)
            if typed(expected) != typed(received):
                return "wrong", (expected, sent, received)
        return "pass", None

    payloads = {
        name: [(n, probe(ref, "write", n)) for n in cases] for name, ref in versions.items()
    }
    return {
        (writer, reader): deliver(ref, samples)
        for reader, ref in versions.items()
        for writer, samples in payloads.items()
    }


def mixed_versions(root, vepo):
    cli = fixture(root, vepo, {"invoice.py": BASE})
    changes = {
        "writer": ('{"total": cents}', '{"total_cents": cents}'),
        "prepare": (
            'message.get("total", 0)',
            'message.get("total_cents", message.get("total", 0))',
        ),
        "reader": ('message.get("total", 0)', 'message.get("total_cents", 0)'),
    }
    for name, (before, after) in changes.items():
        cli("fork", "old", name)
        cli("edit", name, "invoice.py", "--replace", before, "--with", after)
    for reader, result in [("prepare", "activate"), ("reader", "new")]:
        cli("compose", reader, "writer", "--as", result, "--fail-on-conflict")
    refs = pins(cli)
    versions = {name: refs[name] for name in VERSIONS}
    return cli, versions, observe_versions(cli, versions, CASES)


def check_invoice_fixture(root, vepo):
    _, versions, results = mixed_versions(root, vepo)
    expected = {
        (writer, reader): ("wrong", (125, {field: 125}, 0))
        for writers, reader, field in [
            (("old", "prepare"), "new", "total"),
            (("activate", "new"), "old", "total_cents"),
        ]
        for writer in writers
    }
    for w in versions:
        for r in versions:
            if typed(results[w, r]) != typed(expected.get((w, r), ("pass", None))):
                raise SystemExit(f"Unexpected result for {w} -> {r}: {results[w, r]}")
    print("Checked all 16 directions, including", results["new", "old"])


if __name__ == "__main__":
    binary = shutil.which("vepo")
    if not binary:
        raise SystemExit("vepo must be on PATH")
    for experiment in [complementary_changes, interaction, check_invoice_fixture]:
        with tempfile.TemporaryDirectory(prefix="vepo-exp-") as directory:
            try:
                experiment(Path(directory).resolve(), str(Path(binary).resolve()))
            except subprocess.CalledProcessError as error:
                print(error.stderr, file=sys.stderr)
                raise
