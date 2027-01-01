"""Bounded dry-run search. A suggestion never alters the queue result."""

import json
import shutil
import subprocess
import sys
import tempfile
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from delta_experiments import fixture, pins, verify


def strict_queue(cli, ids, check):
    if not check:
        raise ValueError("Refusing unchecked trial")
    try:
        output = cli("queue", "--json", "--strict", *ids, "--", *check)
        code = 0
    except subprocess.CalledProcessError as error:
        if error.returncode not in (1, 3) or not error.output:
            raise
        output, code = error.output, error.returncode
    report = json.loads(output)
    failures = report["solo_failures"]
    if (
        report["landed_oid"] is not None
        or set(report["solo_failed"]) != set(failures)
        or any(failure["exit_code"] != 17 for failure in failures.values())
        or (code == 0 and report["accepted"] != ids)
    ):
        raise RuntimeError("Unexpected queue result")
    # The queue omits the batch exit. Replay failed batches independently before
    # considering any subset. verify raises on unexpected exits and invalid evidence.
    if code and verify(cli, ids, check) not in ("failed", "conflict"):
        raise RuntimeError("Queue failure did not reproduce")
    return code, report


def recover(frozen, accepted, budget, trial):
    """Search larger subsets first. The budget counts attempted subsets, including conflicts."""
    history = []
    names = tuple(frozen)
    for count in range(1, len(names) - len(accepted)):
        for omit in combinations(names, count):
            if len(history) >= budget:
                return "budget exhausted", None, history
            subset = tuple(name for name in names if name not in omit)
            outcome = trial([frozen[name] for name in subset])
            history.append((subset, outcome))
            if outcome == "passed":
                return "proposal", subset, history
    return "no improvement", None, history


CHECK = (sys.executable, "-B", "check.py")


def exercise(root, conflict=False, extended=False):
    files = {
        "provider.py": "def lookup(): return 11\n",
        "caller.py": "import provider\ndef current(): return provider.lookup()\n",
        "tax.py": "RATE = 4\n",
        "fee.py": "FEE = 1\n",
        "a": "0",
        "b": "0",
        "check.py": """import caller, fee, provider, sys, tax
try:
    paired = hasattr(provider, "find") and caller.current() == 11
    if "--fault" in sys.argv and paired and tax.RATE == 5:
        raise SystemExit(91)
    ok = caller.current() == 11 and tax.RATE == 4 and fee.FEE == 1
except AttributeError:
    ok = False
raise SystemExit(0 if ok else 17)
""",
    }
    cli = fixture(root, shutil.which("vepo"), files)
    edits = {
        "P": ("provider.py", "lookup", "find"),
        "C": ("caller.py", "lookup", "find"),
        "X": ("caller.py", "lookup", "missing") if conflict else ("tax.py", "4", "5"),
    }
    if extended:
        edits.update(Y=("fee.py", "1", "2"), A=("a", "0", "1"), B=("b", "0", "1"))
    for name, (path, before, after) in edits.items():
        cli("fork", "old", name)
        cli("edit", name, path, "--replace", before, "--with", after)
    cli("fork", "old", "PC")  # Would be overwritten by concatenating ref names.
    before = pins(cli)
    head = cli.git("rev-parse", "HEAD")
    frozen = {n: before[n] for n in edits}
    ids = list(frozen.values())
    if not conflict and not extended:
        # Only PCX exits 91. Each solo still reports the expected test failure.
        try:
            strict_queue(cli, ids, CHECK + ("--fault",))
        except subprocess.CalledProcessError as error:
            if error.returncode != 91 or error.cmd[1] != "verify":
                raise
        else:
            raise AssertionError("Unexpected batch error allowed rescue")
    code, report = strict_queue(cli, ids, CHECK)
    assert code == (3 if extended else 1)
    assert report["accepted"] == ([before["A"], before["B"]] if extended else [])
    calls = {}

    def trial(group):
        key = tuple(group)
        if key not in calls:
            calls[key] = verify(cli, group, CHECK)
        return calls[key]

    limit = 21 if extended else 3
    exhausted, _, short = recover(frozen, report["accepted"], 2, trial)
    assert exhausted == "budget exhausted" and len(calls) == 2
    state, suggestion, history = recover(frozen, report["accepted"], limit, trial)
    assert history[:2] == short and len(calls) == len(history)
    assert history[0][1] == ("conflict" if conflict else "failed")
    assert state == "proposal"
    assert suggestion == tuple("PCAB" if extended else "PC")
    assert len(history) == (16 if extended else 3)
    assert [row[0] for row in history[:3]] == [
        tuple(n for n in edits if n != omit) for omit in ("P", "C", "X")
    ]
    # Recheck with the actual strict queue; the original decision must be unchanged.
    confirmed, _ = strict_queue(cli, [before[n] for n in suggestion], CHECK)
    assert confirmed == 0
    again, original = strict_queue(cli, ids, CHECK)
    assert (again, original["accepted"]) == (code, report["accepted"])
    if extended:
        valid = [
            group
            for size in range(7)
            for group in combinations(edits, size)
            if trial([before[n] for n in group] or [before["old"]]) == "passed"
        ]
        assert len(calls) == 64 and max(valid, key=len) == suggestion
    after, current_head = pins(cli), cli.git("rev-parse", "HEAD")
    assert before == after and current_head == head
    print(
        "Original strict exit",
        code,
        "suggestion",
        suggestion,
        "trials",
        len(history),
        "plus two failed-batch replays",
    )


if __name__ == "__main__":
    for conflict, extended in [(False, False), (True, False), (False, True)]:
        with tempfile.TemporaryDirectory() as directory:
            exercise(Path(directory).resolve(), conflict, extended)
