"""Exact expectations using public evidence only."""

import collections
import itertools
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from probes import NAMES

PAIRS = list(itertools.combinations(NAMES, 2))


def eligible(r):
    u = r["usage"]
    return bool(
        u
        and u["output_tokens"] <= 6400
        and r["usd"] <= 0.35
        and r["wall_s"] <= 300
        and len(r["trials"]) <= 6
        and len({x["call"] for x in r["trials"]}) <= 3
        and not r.get("timeout")
    )


def pick(rows, profiles):
    return next(
        (i for i, flags in rows.items() if all(flags[n] is True for n in profiles)),
        "none",
    )


def hits(rows):
    return [n for n in NAMES if any(flags[n] is False for flags in rows.values())]


def best(previous):
    c = collections.Counter(n for task in previous for n in task)
    scores = [c[i] + c[j] for i, j in PAIRS]
    return [p for p, s in zip(PAIRS, scores) if s == max(scores)]


def choose(rows, history, k):
    votes = collections.Counter()
    seen = collections.Counter()
    m = math.comb(len(history), k)
    for subset in itertools.combinations(history, k):
        pairs = best(subset)
        for pair in pairs:
            w = 1 / (m * len(pairs))
            votes[pick(rows, pair)] += w
            for n in pair:
                seen[n] += w
    assert abs(sum(votes.values()) - 1) < 1e-10 and abs(sum(seen.values()) - 2) < 1e-10
    return dict(votes=dict(votes), profiles=dict(seen))


def test():
    a, b, c = NAMES[:3]
    flags = {n: True for n in NAMES}
    rows = {"0": {**flags, a: False, c: None}, "1": flags}
    assert hits(rows) == [a] and pick(rows, [c]) == "1" and pick(rows, []) == "0"
    assert best([[a, b], [a, b], [c]]) == [(a, b)]
    assert choose(rows, [[a, b]], 1)["votes"] == {"1": 1}
    assert choose(rows, [[a, b]], 0) == choose(rows, [[c]], 0)
    assert abs(choose(rows, [], 0)["votes"]["0"] - 15 / 28) < 1e-10
    assert pick({"0": rows["0"]}, [c]) == "none"


def evaluate(rep):
    from measure import ORDER, S, folder, read, sha

    bank = {}
    out = {}
    for t in ORDER:
        f = S / "matrix" / rep / t / "receipt.json"
        r = read(f)
        v = read(folder(rep, t) / "result.json")
        assert r["probe_code"] == sha(S / "probes.py") and r["reference"] == sha(
            S / "cases" / t / "public/more_itertools/more.py"
        )
        assert r["proposals"] == [x["sha"] for x in v["trials"]]
        assert list(r["checks"]) == [
            str(i) for i, x in enumerate(v["trials"]) if x["verdict"] == "pass"
        ]
        assert all(set(d) == set(NAMES) for d in r["checks"].values())
        bank[t] = r["checks"] if eligible(v) else {}
        out[t] = dict(
            receipt=sha(f),
            eligible=eligible(v),
            hits=hits(bank[t]),
            B=pick(bank[t], []),
            full=pick(bank[t], NAMES),
        )
    for t in ORDER:
        prior = [out[o]["hits"] for o in ORDER if o != t]
        out[t]["exposure"] = [choose(bank[t], prior, k) for k in range(len(ORDER))]
    return out


if __name__ == "__main__":
    from measure import S, check_pins, read, sha, write

    test()
    check_pins()
    out = {rep: evaluate(rep) for rep in ["1", "2"]}
    dest = S / "prior_choices.json"
    if dest.exists():
        assert read(dest) == out
    else:
        write(dest, out)
    print("prior choices", sha(dest))
