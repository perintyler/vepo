"""Prove a per-pair minimum number of distinct temporary switches when possible."""

import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path

from detour_bounds import WITNESSES, decode
from line_edits import read_snapshot
from migration_check import require
from order_blocks import Work
from route_cuts import check, index, learn, literal, propagate
from routing_domains import Domains, PAIRS, project, splice, valid
from visit_route import REFS


GUARD = Path(__file__).with_name("guard_pair.json")


def formula(router, a, b, pools, work):
    """Seek one model at the proved budget and safe distance from both ends."""
    active = a ^ b
    rows = list(router.rules)
    for _, pool in pools:
        cost = min(len(router.groups[i]) for i in pool)
        choices = [i for i in sorted(pool) if len(router.groups[i]) == cost]
        active.update(choices)
        change = tuple(-literal(i, a) for i in choices)
        work.charge("budget", len(change)**2, 500000)
        rows.append(change)
        rows.extend((-i, -j) for i, j in combinations(change, 2))
    for edge in router.basis:
        for state in (a, b):
            rows.append(tuple(literal(i, state) for i in sorted(edge)))
    fixed = {literal(i, a) for i in router.labels if i not in active}
    return active, [tuple(i for i in row if -i not in fixed)
                    for row in rows if not fixed.intersection(row)]


def repair(active, rows, preferred, work):
    """Branch both ways on a literal in a violated preferred completion."""
    frequency = Counter(abs(i) for row in rows for i in row)
    stack = [()]
    while stack:
        work.charge("nodes", 1, 50000)
        trail = stack.pop()
        facts = propagate(rows, trail, work)
        if facts is None:
            continue
        candidate = {i for i in active if i in facts or (-i not in facts and i in preferred)}
        best = None
        for row in rows:
            work.charge("probe", len(row))
            if any((abs(x) in candidate) == (x > 0) for x in row):
                continue
            live = [x for x in row if -x not in facts]
            require(len(live) >= 2)
            if best is None or len(live) < len(best):
                best = live
        if best is None:
            return candidate
        x = min(best, key=lambda i: (-frequency[abs(i)], abs(i)))
        stack.extend((trail + (-x,), trail + (x,)))
    return None


class Minimum(Domains):
    def __init__(self, old, new):
        super().__init__(old, new)
        self.occurrences = index(self.rules)
        # No fixed helper list here. Check the exact paid set on replay instead.
        self.helpers = set(self.rep)

    def between(self, start, end):
        require((start | end) <= self.rep.keys())
        a, b = [{self.rep[i] for i in state} for state in (start, end)]
        require(self.expand(a) == start and self.expand(b) == end)
        require(all(valid(s, self.clauses) for s in (start, end)))
        require(all(valid(s, self.rules) for s in (a, b)))
        work = Work()
        result = dict(status="unresolved", work=work)
        try:
            pools = learn(self.occurrences, self.labels, self.basis, a, b, work)
            lower = check(self.rules, self.labels, self.groups, a, b, pools, work)
            result.update(lower=lower, pools=[[sorted(h), sorted(g)] for h, g in pools])
            middle = b
            if self.obstruction(a ^ b) is not None:
                active, rows = formula(self, a, b, pools, work)
                proposal = repair(active, rows, b, work)
                if proposal is None:
                    result["reason"] = "no matching midpoint"
                    return result, None
                middle = proposal | (a - active)
            require(valid(middle, self.rules))
            steps = []
            for x, y in ((a, middle), (middle, b)):
                require(self.obstruction(x ^ y) is None)
                changed, rows = project(x, y, self.rules)
                steps.extend(splice(changed, rows, self.labels, self.menu,
                                    self.masks, work, width=2))
            moves = [self.expand(t) for t in steps]
            verified = self.verify(start, end, moves)
            paid = self.expand((a ^ middle) & (b ^ middle))
            require(set(verified["temporary"]) == paid and len(paid) == lower)
            result.update(verified, status="optimal")
            return result, moves
        except OverflowError as error:
            result["reason"] = str(error)
            return result, None


def challenges(router):
    for name, file in (("basis", PAIRS), ("worst", WITNESSES), ("guard", GUARD)):
        for j, pair in enumerate(json.loads(file.read_bytes())):
            yield name + str(j), [decode(s, router.rep) for s in pair]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ranks", nargs=2, type=int)
    parser.add_argument("--moves", action="store_true")
    args = parser.parse_args()
    router = Minimum(*(read_snapshot(ref) for ref in REFS))
    cases = challenges(router)
    if args.ranks:
        cases = [("indexed", [router.indexed(i) for i in args.ranks])]
    results = {}
    for name, pair in cases:
        record, moves = router.between(*pair)
        if args.moves and moves is not None:
            record["moves"] = list(map(sorted, moves))
        results[name] = record
    print(json.dumps(results, sort_keys=True))


if __name__ == "__main__":
    main()
