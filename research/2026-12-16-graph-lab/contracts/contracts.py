"""Borrow a descendant test to search for minimal missing sibling edits.

Python 3.9+. Run on a dedicated remote host with python3 -B contracts.py > contracts.json.
Only the trusted generated fixtures below execute. This experiment has no Vepo dependency.
"""
import hashlib
import itertools
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


BASE = {
    "invoice.py": "from meter import seconds\ndef charge(ms): return 2 * seconds(ms)\n",
    "meter.py": ("from adjustment import adjust\ndef seconds(ms):\n"
                 "    whole, fraction = divmod(ms, 1000)\n"
                 "    return whole + adjust(fraction)\n"),
    "adjustment.py": "def adjust(fraction): return 0\n",
    "policy.py": "ROUND_UP = False\n",
}
ACTOR = {"invoice.py": "from meter import seconds\ndef charge(ms): return 3 * ((seconds(ms) + 59) // 60)\n"}
FUTURE = {"test_invoice.py": "from invoice import charge\nassert charge(60001) == 6\n"}
SIBLINGS = {
    "ceil": {"meter.py": "def seconds(ms): return (ms + 999) // 1000\n"},
    "adjust": {"adjustment.py": ("from policy import ROUND_UP\n"
                                 "def adjust(fraction): return int(ROUND_UP and fraction != 0)\n")},
    "enable": {"policy.py": "ROUND_UP = True\n"},
    "special_case": {"meter.py": "def seconds(ms): return 61 if ms == 60001 else ms // 1000\n"},
    "delete_test": {"test_invoice.py": None},
    "broken_import": {"meter.py": "from missing_clock_module_for_fixture import seconds\n"},
    "competing_tariff": {"invoice.py": "def charge(ms): return 3 * ((ms + 59999) // 60000)\n"},
}
# An independent product requirement generates a second set of examples.
# No candidate reads this list from its working directory.
HOLDOUT = [(0, 0), (1, 3), (59999, 3), (60000, 3), (119999, 6), (120001, 9), (3600001, 183)]
CHILD = r"""
import sys, pathlib, json, hashlib
root = pathlib.Path.cwd()
sys.path.insert(0, str(root))
test, probes = json.load(sys.stdin)
try:
    import invoice, meter, adjustment, policy
    for module in (invoice, meter, adjustment, policy):
        if pathlib.Path(module.__file__).resolve().parent != root:
            raise RuntimeError("wrong import origin")
    # Model discovery separately. A missing test is never evidence of a pass.
    discovered = list(root.glob('test_*.py'))
    if any(p.read_text() != test for p in discovered):
        raise RuntimeError("test changed")
    try:
        exec(compile(test, '<pinned descendant test>', 'exec'), {})
        borrowed = "pass"
    except AssertionError:
        borrowed = "fail"
    actual = invoice.charge(60001)
    different = []
    for ms, expected in probes:
        got = invoice.charge(ms)
        if got != expected:
            different.append([ms, expected, got])
    print(json.dumps(dict(borrowed=borrowed, actual=actual, discovered=len(discovered),
                          discrepancies=different, test_sha256=hashlib.sha256(test.encode()).hexdigest())))
except Exception as exc:
    print(json.dumps(dict(borrowed="unknown", reason=type(exc).__name__)))
"""


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def execute(tree):
    with tempfile.TemporaryDirectory(prefix="contracts-") as temp:
        root = Path(temp)
        for name, text in tree.items():
            (root / name).write_text(text)
        if {p.name: p.read_text() for p in root.iterdir()} != tree:
            raise ValueError("materialized tree differs from requested inputs")
        result = subprocess.run([sys.executable, "-I", "-B", "-c", CHILD],
                                cwd=root, input=json.dumps([FUTURE["test_invoice.py"], HOLDOUT]),
                                env={"PATH": os.environ["PATH"], "HOME": temp},
                                capture_output=True, text=True, timeout=10)
        if result.returncode:
            raise RuntimeError(result.stderr)
        return json.loads(result.stdout)


def trial(actor, names):
    tree = {**BASE, **FUTURE}
    edited = {}
    for patch in ([ACTOR] if actor else []) + [SIBLINGS[n] for n in names]:
        for path, source in patch.items():
            if path in edited and edited[path] != source:
                return {"state": "conflict", "path": path}
            edited[path] = source
            if source is None:
                tree.pop(path)
            else:
                tree[path] = source
    attempts = [execute(tree), execute(tree)]
    row = dict(tree_sha256=sha(json.dumps(tree, sort_keys=True)), attempts=attempts)
    result = attempts[0]
    if result != attempts[1] or result["borrowed"] == "unknown":
        state = "unknown"
    elif result["borrowed"] == "fail":
        state = "fail"
    elif result["discrepancies"]:
        state = "overfit"
    else:
        state = "pass"
    row.update(state=state, discovered=result.get("discovered"))
    return row


def main():
    by_set = {}
    minimal = []
    for size in range(3):
        for names in itertools.combinations(SIBLINGS, size):
            sibling = trial(False, names)
            combined = trial(True, names)
            by_set[names] = dict(siblings=list(names), without_actor=sibling, with_actor=combined)
            if not names or sibling["state"] != "fail" or combined["state"] != "pass":
                continue
            # Every strict subset must still fail the exact pinned assertion.
            if all(by_set[subset]["with_actor"]["state"] == "fail"
                   for width in range(size) for subset in itertools.combinations(names, width)):
                minimal.append(names)
    assert by_set[()]["without_actor"]["state"] == by_set[()]["with_actor"]["state"] == "fail"
    assert by_set[("competing_tariff",)]["without_actor"]["state"] == "pass"
    assert by_set[("competing_tariff",)]["with_actor"]["state"] == "conflict"
    assert by_set[("delete_test",)]["with_actor"]["discovered"] == 0
    assert by_set[("delete_test",)]["with_actor"]["state"] == "fail"
    assert by_set[("special_case",)]["with_actor"]["state"] == "overfit"
    assert by_set[("broken_import",)]["with_actor"]["state"] == "unknown"
    assert minimal == [("ceil",), ("adjust", "enable")], minimal
    rows = list(by_set.values())
    runs = sum(len(r[k].get("attempts", [])) for r in rows for k in ("without_actor", "with_actor"))
    print(json.dumps(dict(experiment="Borrow a descendant's assertion to find missing siblings",
                          scope="controlled, Python only, at most two siblings, whole-file composition",
                          actor=ACTOR, base=BASE, siblings=SIBLINGS, holdouts=HOLDOUT,
                          donor_parents=["actor", "ceil"], donor_test=FUTURE,
                          test_sha256=sha(FUTURE["test_invoice.py"]), minimal_sibling_sets=minimal,
                          python=sys.version, subprocesses=runs, rows=rows), indent=2))


if __name__ == "__main__":
    main()
