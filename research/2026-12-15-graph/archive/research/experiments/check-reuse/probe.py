"""Compare input predictions with real executions. Never skip a check."""

import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, replace
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from delta_experiments import fixture, pins, typed


@dataclass(frozen=True)
class Observation:
    candidate: str
    suite: str
    inputs: dict
    outcome: dict
    complete: bool = True


def digest(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def eligible(row):
    suite, inputs, outcome = row.suite, row.inputs, row.outcome
    fields = {"runner", "config", "deps", "tool", "env", "override", "directory", "command"}
    if (
        row.complete is not True
        or not digest(row.candidate)
        or suite not in ("price", "shipping")
        or not isinstance(inputs, dict)
        or set(inputs) != fields | {suite}
        or inputs["command"] != [sys.executable, "-B", "runner.py", suite]
        or not all(digest(inputs[k]) for k in (suite, "runner", "config", "deps"))
        or (inputs["override"] is not None and not digest(inputs["override"]))
        or (inputs["env"] is not None and not isinstance(inputs["env"], str))
        or not isinstance(outcome, dict)
        or set(outcome) != {"tests", "result", "exit"}
        or type(outcome["result"]) is not int
        or type(outcome["exit"]) is not int
        or outcome["exit"] not in (0, 17)
    ):
        return False
    tool = inputs["tool"]
    if (
        not isinstance(tool, list)
        or len(tool) != 3
        or tool[0] != sys.version
        or not digest(tool[1])
        or not digest(tool[2])
    ):
        return False
    files, tests = inputs["directory"], outcome["tests"]
    if not isinstance(files, list) or not files or not isinstance(tests, dict):
        return False
    names = []
    for item in files:
        if not isinstance(item, list) or len(item) != 2 or not digest(item[1]):
            return False
        name = item[0]
        if not isinstance(name, str) or name in ("", ".", "..") or "/" in name or "\0" in name:
            return False
        names.append(name)
    # Within this instrumented runner, skipped tests are recognizable by content.
    # Contradictory test states and exit statuses cannot establish a grouping.
    skipped = hashlib.sha256(b"skip").hexdigest()
    fail = inputs["override"] is not None
    expected_status = "fail" if fail else "pass"
    return (
        names == sorted(set(names))
        and tests
        == {name: "skip" if value == skipped else expected_status for name, value in files}
        and outcome["exit"] == (17 if fail else 0)
    )


class Shadow:
    def __init__(self):
        self.groups = {}
        self.disagreements = []
        self.excluded = []
        self.runs = 0

    def record(self, row, omit=()):
        self.runs += 1
        if not eligible(row):
            self.excluded.append(row)
            return
        key = row.suite, typed({k: v for k, v in row.inputs.items() if k not in omit})
        first = self.groups.setdefault(key, row)
        if typed(first.outcome) != typed(row.outcome):
            reason = "unstable" if row.candidate == first.candidate else "different outcomes"
            self.disagreements.append((reason, first, row))


# This bounded runner declares every input it reads. Arbitrary shell checks are opaque.
RUNNER = """import hashlib, json, os, pathlib, sys
Path = pathlib.Path
def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
suite = sys.argv[1]
files = sorted(Path('tests').iterdir())
inputs = {
    suite: digest(suite),
    'runner': digest('runner.py'),
    'config': digest('settings'),
    'deps': digest('requirements.txt'),
    'tool': [sys.version, digest(sys.executable), digest('tool-version')],
    'env': os.environ.get('CHECK_MODE'),
    'override': digest('override') if Path('override').exists() else None,
    'directory': [(f.name, digest(f)) for f in files],
}
value = int(Path(suite).read_text())
fail = inputs['override'] is not None
tests = {f.name: ('skip' if f.read_text() == 'skip' else 'fail' if fail else 'pass')
         for f in files}
outcome = {'tests': tests, 'result': value * 2 if suite == 'price' else value + 1}
print(json.dumps([inputs, outcome]))
raise SystemExit(17 if fail else 0)
"""


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate field")
    return result


def run(cli, candidate, suite):
    command = [sys.executable, "-B", "runner.py", suite]
    status = 0
    try:
        output = cli("run", candidate, "--no-capture", "--", *command)
    except subprocess.CalledProcessError as error:
        if error.returncode != 17:
            return Observation(candidate, suite, {}, {"setup_error": error.returncode}, False)
        output, status = error.output, 17
    try:
        inputs, outcome = json.loads(output, object_pairs_hook=unique_object)
        if "command" in inputs or "exit" in outcome:
            raise ValueError("Reserved observation field")
        row = Observation(
            candidate, suite, {**inputs, "command": command}, {**outcome, "exit": status}
        )
        if not eligible(row):
            raise ValueError("Invalid observation")
    except (ValueError, TypeError):
        return Observation(candidate, suite, {}, {"opaque": True}, False)
    return row


def validate_matrix(refs, variants, rows):
    if len({refs[name] for name in variants}) != 8:
        raise ValueError("Expected eight distinct candidate pins")
    for name, (price, shipping) in variants.items():
        expected = (("price", price, price * 2), ("shipping", shipping, shipping + 1))
        for suite, value, result in expected:
            row = rows[name, suite]
            if (
                not eligible(row)
                or row.candidate != refs[name]
                or row.suite != suite
                or row.inputs[suite] != hashlib.sha256(str(value).encode()).hexdigest()
                or row.outcome != {"tests": {"test_a": "pass"}, "result": result, "exit": 0}
            ):
                raise ValueError(f"Unexpected {suite} evidence for {name}")


def negative_controls(refs, variants, rows):
    row = rows["v10", "shipping"]
    inputs, outcome = row.inputs, row.outcome
    wrong = replace(row, outcome=dict(outcome, result=99))
    for pins_to_test, rows_to_test in [
        (dict(refs, v21=refs["v20"]), rows),
        (refs, {**rows, ("v10", "shipping"): wrong}),
    ]:
        try:
            validate_matrix(pins_to_test, variants, rows_to_test)
        except ValueError:
            continue
        raise AssertionError("Invalid variant matrix accepted")
    more_tests = inputs["directory"] + [["test_b", inputs["deps"]]]
    invalid = [
        replace(row, outcome={"tests": outcome["tests"], "exit": 0}),
        replace(row, outcome=dict(outcome, result=True)),
        replace(row, outcome=dict(outcome, tests={"test_a": "fail"})),
        replace(row, outcome=dict(outcome, tests={"test_a": "skip"})),
        replace(row, outcome=dict(outcome, tests={"test_a": "unknown"})),
        replace(row, inputs=dict(inputs, shipping=None)),
        replace(row, inputs=dict(inputs, tool=[sys.version, "bad", "bad"])),
        replace(row, inputs=dict(inputs, directory=more_tests)),
    ]
    shadow = Shadow()
    for bad in invalid:
        shadow.record(bad)
        reported = {k: v for k, v in bad.inputs.items() if k != "command"}
        observed = {k: v for k, v in bad.outcome.items() if k != "exit"}
        output = json.dumps([reported, observed])
        parsed = run(lambda *args, response=output: response, bad.candidate, bad.suite)
        assert not parsed.complete
    assert shadow.excluded == invalid and not shadow.groups


def exercise(root):
    cli = fixture(
        root,
        shutil.which("vepo"),
        {
            "runner.py": RUNNER,
            "price": "1",
            "shipping": "0",
            "settings": "a",
            "requirements.txt": "a",
            "tool-version": "a",
            "tests/test_a": "run",
        },
    )
    variants = {}
    for price, shipping in product([1, 2], range(4)):
        name = f"v{price}{shipping}"
        variants[name] = (price, shipping)
        cli("fork", "old", name)
        for path, before, after in [("price", "1", str(price)), ("shipping", "0", str(shipping))]:
            if before != after:
                cli("edit", name, path, "--replace", before, "--with", after)
    refs = pins(cli)
    rows = {
        (name, suite): run(cli, refs[name], suite)
        for name, suite in product(variants, ("price", "shipping"))
    }
    validate_matrix(refs, variants, rows)
    negative_controls(refs, variants, rows)
    regular, control = Shadow(), Shadow()
    for row in rows.values():
        regular.record(row)
        control.record(row, omit={"price"})
    assert (regular.runs, len(regular.groups), regular.disagreements, regular.excluded) == (
        16,
        6,
        [],
        [],
    )
    assert len(control.disagreements) == 4
    for reason, first, later in control.disagreements:
        assert first.suite == later.suite == "price" and first.candidate != later.candidate
        assert (first.outcome["result"], later.outcome["result"]) == (2, 4)

    for name, path in [
        ("override", "override"),
        ("extra", "tests/test_b"),
        ("config", "settings"),
        ("deps", "requirements.txt"),
        ("tool", "tool-version"),
        ("skip", "tests/test_a"),
    ]:
        cli("fork", "old", name)
        source = root / "change"
        source.write_text({"override": "", "extra": "run", "skip": "skip"}.get(name, "b"))
        cli("edit", name, path, "--file", str(source))
    cli("fork", "old", "missing")
    cli("rm", "missing", "settings")
    refs = pins(cli)
    extra = Shadow()
    rows = {}
    for name in ["old", "override", "extra", "config", "deps", "tool", "skip", "missing"]:
        rows[name] = run(cli, refs[name], "price")
        extra.record(rows[name])
    assert len(extra.groups) == 7 and extra.excluded == [rows["missing"]]
    assert rows["override"].outcome["exit"] == 17
    assert rows["extra"].outcome["exit"] == rows["old"].outcome["exit"] == 0
    assert rows["extra"].outcome["tests"] != rows["old"].outcome["tests"]
    assert rows["skip"].outcome["tests"] == {"test_a": "skip"}
    baseline = rows["old"]
    repeated = run(cli, refs["old"], "price")
    extra.record(repeated)
    assert repeated == baseline and not extra.disagreements
    extra.record(replace(baseline, outcome=dict(baseline.outcome, result=99)))
    assert extra.disagreements[0][0] == "unstable"
    print(
        "16 checks executed, six groups, four control mismatches. File, tool and test changes detected."
    )


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        exercise(Path(directory).resolve())
