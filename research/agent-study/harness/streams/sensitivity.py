"""Post-hoc sensitivity only. Keep the primary outcome intact."""

import signal
import sys
from pathlib import Path

S = Path(__file__).resolve().parent
sys.path[:0] = [str(S), str(S / "private")]
import held
from grade import freeze
from measure import ORDER, folder, read, write

signal.signal(signal.SIGALRM, held.on_timeout)
signal.alarm(30)
seal = freeze()
cases = []
totals = {}
for rep in ["1", "2"]:
    for t in ORDER:
        v = folder(rep, t)
        scores = read(S / "verification" / rep / (t + ".json"))["scores"]
        rv = read(v / "result.json")
        changes = {}
        for k, g in scores.items():
            f = (
                (folder(rep, t, "A") / "submission.py")
                if k == "A"
                else (v / rv["trials"][int(k)]["file"])
            )
            a, b = held.load_functions(t, f)
            diffs = []
            for i, c in enumerate(held.CASES[t], 1):
                if held.observe(a, c) != held.observe(b, c):
                    diffs.append(i)
            assert g["passed"] == (not diffs)
            if diffs:
                cases.append(dict(rep=rep, task=t, choice=k, disagreements=diffs))
            changes[k] = not any(i != 11 or t != "intersperse" for i in diffs)
        p = read(S / "prior_choices.json")[rep][t]
        for key, policy in [
            ("A", {"A": 1}),
            ("B", {p["B"]: 1}),
            ("all", {p["full"]: 1}),
        ] + [(str(i), x["votes"]) for i, x in enumerate(p["exposure"])]:
            totals[key] = totals.get(key, 0) + sum(
                w * changes.get(k, False) for k, w in policy.items()
            )
result = dict(
    seal=seal, disagreements=cases, verified_excluding_negative_intersperse=totals
)
write(S / "sensitivity.json", result)
print(result)
