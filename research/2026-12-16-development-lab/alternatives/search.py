"""Offline search over trusted constructed SQL revisions. Python 3.9+."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
import sqlite3

ARCHIVE = Path(__file__).with_name("archive.json").read_bytes()
assert hashlib.sha256(ARCHIVE).hexdigest() == "f94fc88c864cd4d2fb492eed5a994812df347e138fb86361dcce52a75c8c51f5"
BASE, EDITS = (json.loads(ARCHIVE)[k] for k in ("base", "edits"))
TASK = "Latest message per thread excluding muted messages then keep starred winners"
# The two editable SELECTs share one fixed interface and one unchanged reduction.
TEMPLATE = """WITH eligible AS ({eligible}),
latest AS (SELECT * FROM eligible WHERE id IN
          (SELECT MAX(id) FROM eligible GROUP BY thread))
{report}"""
FLAGS = "hmus"  # hidden, muted, unread, starred
WEAK = ("as", "bms")


def fixtures(threads, flags):
    options = ["".join(subset) for n in range(len(flags) + 1)
               for subset in itertools.combinations(flags, n)]
    for pattern in threads:
        for values in itertools.product(options, repeat=len(pattern)):
            yield tuple(t + value for t, value in zip(pattern, values))


def oracle(case):
    # Forward fold in arrival order. A non-starred message can replace a star.
    current = {}
    for index, row in enumerate(case, 1):
        if "m" not in row:
            current[row[0]] = index
    return tuple(sorted((i for i in current.values() if "s" in case[i-1]), reverse=True))


def candidates(names):
    for size in range(3):
        for ids in itertools.combinations(names, size):
            edits = {EDITS[name][1]: EDITS[name][2] for name in ids}
            if len(edits) == size:
                yield "+".join(ids) or "base", TEMPLATE.format(**(BASE | edits))


def lexical():
    def words(s):
        return set(re.findall("[a-z]+", s.lower()))
    query = words(TASK)
    return dict(sorted(((name, len(words(description) & query))
                        for name, (description, *_) in EDITS.items()),
                       key=lambda item: (-item[1], item[0])))


def predictions(db, case, sql):
    db.execute("DELETE FROM events")
    db.executemany("INSERT INTO events VALUES (?,?,?,?,?,?)",
                   [(i, row[0], *(flag in row for flag in FLAGS))
                    for i, row in enumerate(case, 1)])
    return {name: tuple(row[0] for row in db.execute(query)) for name, query in sql.items()}


def ask(db, survivors, case):
    expected = oracle(case)
    actual = predictions(db, case, survivors)
    keep = {name: sql for name, sql in survivors.items() if actual[name] == expected}
    return keep, dict(events=case, expected=expected, remaining=list(keep),
                      rejected={key: result for key, result in actual.items() if key not in keep})


def choose(table, survivors):
    # Maximize the number of candidate pairs separated WITHOUT consulting labels.
    # Prefer shorter cases with fewer flags, then stable lexicographic order.
    def key(case):
        outputs = [table[case][name] for name in survivors]
        separated = sum(x != y for x, y in itertools.combinations(outputs, 2))
        return -separated, len(case), sum(map(len, case)), case
    best = min(table, key=key)
    return best if key(best)[0] else None


def audit(db, survivors):
    failures = {name: 0 for name in survivors}
    first = {}
    total = 0
    for case in fixtures(["aaa", "aab", "aba", "abb", "abc"], "ms"):
        total += 1
        expected = oracle(case)
        for name, observed in predictions(db, case, survivors).items():
            if observed != expected:
                failures[name] += 1
                first.setdefault(name, dict(events=case, expected=expected, observed=observed))
    return dict(cases=total, failures=failures, counterexamples=first)


def union_check(db, queries, examples):
    """Which pairs would look sufficient from their individual test records?"""
    passes = {name: [] for name in queries}
    for example in examples:
        case = example["events"]
        for name, result in predictions(db, case, queries).items():
            passes[name].append(result == example["expected"])
    suggested = []
    for pair in queries:
        if "+" in pair:
            a, b = pair.split("+")
            if all(x or y for x, y in zip(passes[a], passes[b])):
                suggested.append(pair)
    return dict(predicted=suggested, rejected_after_merge=[p for p in suggested if not all(passes[p])])


def run(omit=None):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE events(id INTEGER PRIMARY KEY, thread TEXT, hidden INT, muted INT, unread INT, starred INT)")
    names = [name for name in EDITS if name != omit]
    all_queries = dict(candidates(names))
    survivors, weak = ask(db, all_queries, WEAK)
    table = {case: predictions(db, case, survivors)
             for case in fixtures(["a", "aa", "ab"], FLAGS)}
    questions = []
    while len(survivors) > 1 and (case := choose(table, survivors)):
        survivors, evidence = ask(db, survivors, case)
        questions.append(evidence)
    heldout = audit(db, survivors)
    passed = {name: survivors[name] for name, count in heldout["failures"].items() if not count}
    result = dict(requirement=TASK, omitted=omit, keyword_overlap={k:v for k,v in lexical().items() if k != omit},
                  queries=len(all_queries),
                  conflicting_pairs=len(names) * (len(names)-1)//2 - (len(all_queries)-1-len(names)),
                  weak=weak, pool=len(table), questions=questions,
                  before_audit=list(survivors), coverage_union=union_check(db, all_queries, [weak] + questions),
                  holdout=heldout, review=passed)
    db.close()
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--omit", choices=list(EDITS))
    print(json.dumps(run(parser.parse_args().omit), indent=2))
