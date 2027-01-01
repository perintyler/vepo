"""Certify and attain the optimal worst temporary support on the staged family."""

import argparse
import json

from detour import (Detour, HINTS, library, mask_table, normalize, pack_pair, project,
                    reduce_plan, shorten, splice, valid)
from detour_bounds import WITNESSES, closure, decode, lower, patterns
from line_edits import read_snapshot
from migration_check import require
from order_blocks import Work
from splice_proof import discover, files
from visit_route import REFS


PLAN = ((1534,), (-1247,), (-211,), (-125,), (122,), (205,), (1240,), (1599,),
        (-213,), (206, 217))
# Initial common literal, omitted assignments.
CASES = ((None, ()), (-122, (1247, 1240)), (1247, (1599,)))


def signed(plan):
    return tuple(x for group in plan for x in group)


def choose(shared, policies=CASES):
    """Each predicate is the opposite of one prescribed value."""
    candidates = []
    for i, (trigger, omit) in enumerate(policies):
        if trigger is None or abs(trigger) in shared:
            candidates.append((len(shared.difference(omit)), i))
    require(candidates)
    return min(candidates)


def cover(survivors, policies=CASES):
    # Only the intersection can contribute temporary switches.
    shared = {a & b for a in survivors for b in survivors}
    return max(choose(m, policies)[0] for m in shared)


class Policy:
    def __init__(self, trigger, omit, labels, rules, work):
        self.trigger = trigger
        self.plan = [tuple(x for x in row if abs(x) not in omit) for row in PLAN]
        self.plan = [row for row in self.plan if row]
        require(set(map(abs, signed(self.plan))) ==
                set(map(abs, signed(PLAN))) - set(omit))
        facts = set()
        if trigger is not None:
            require(-trigger in signed(PLAN))
            facts = closure(rules, {trigger}, work)
        assigned = set(map(abs, signed(self.plan)))
        # These are initial consequences. Freeze them explicitly in the subproblem.
        self.fixed = {x for x in facts if abs(x) not in assigned}
        self.labels = {v: labels[v] for v in labels if v not in self.fixed and -v not in self.fixed}
        self.rules = [tuple(x for x in c if -x not in self.fixed)
                      for c in rules if not self.fixed.intersection(c)]
        require(all(self.rules))
        self.free, self.residual = reduce_plan(self.labels, self.rules, self.plan)
        hints = [set(t) & self.free.keys() for t in HINTS]
        self.proof = Work()
        tests = discover(self.free, self.residual, self.proof, width=2,
                         hints=[t for t in hints if len(t) > 1])
        self.groups = len(tests)
        self.menu = [g for g in library(self.free, self.free, tests) if files(g, self.free) <= 2]
        self.masks = mask_table(self.free, self.menu)

    def route(self, start, end):
        for state in (start, end):
            required = self.fixed | ({self.trigger} if self.trigger is not None else set())
            require(all((abs(x) in state) == (x > 0) for x in required))
        x, y = start & self.labels.keys(), end & self.labels.keys()
        require(valid(x, self.rules) and valid(y, self.rules))
        if files(x ^ y, self.labels) <= 2:
            return [x ^ y] if x != y else []
        try:
            direct = pack_pair(x, y, self.labels, self.rules)
        except OverflowError:
            direct = None
        if direct is not None:
            return direct
        a, left = normalize(x, self.plan)
        b, right = normalize(y, self.plan)
        changed, rows = project(a, b, self.residual)
        require(changed <= self.free.keys())
        middle = splice(changed, rows, self.free, self.menu, self.masks, Work(), width=2)
        return shorten(x, y, left + middle + right[::-1], self.rules, self.labels)


class Optimal(Detour):
    def __init__(self, old, new):
        super().__init__(old, new)
        work = Work()
        prescribed = signed(PLAN)
        self.helpers = set(map(abs, prescribed))
        require(all(self.groups[v] == {v} for v in self.helpers))
        self.policies = [Policy(trigger, omit, self.labels, self.rules, work)
                         for trigger, omit in CASES]
        survivors = patterns(self.rules, prescribed, work)
        self.limit = cover(survivors)
        size, worst, self.witness = lower(self, work)
        require(size == len(self.helpers) == 11 and worst == self.limit == 7)
        self.proof = dict(list_size=size, worst=worst, surviving=len(survivors),
                          groups=[p.groups for p in self.policies],
                          reads=[p.proof["read"] for p in self.policies], checks=work)

    def between(self, start, end):
        require((start | end) <= self.rep.keys())
        a, b = [{self.rep[x] for x in s} for s in (start, end)]
        require(self.expand(a) == start and self.expand(b) == end)
        common = {abs(x) for x in signed(PLAN)
                  if all((abs(x) in state) != (x > 0) for state in (a, b))}
        cap, i = choose(common)
        moves = [self.expand(step) for step in self.policies[i].route(a, b)]
        result = self.verify(start, end, moves)
        require(len(result["temporary"]) <= cap <= self.limit)
        return dict(result, policy=i, cap=cap), moves


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ranks", type=int, nargs=2, metavar=("START", "END"))
    parser.add_argument("--moves", action="store_true")
    args = parser.parse_args()
    router = Optimal(*(read_snapshot(ref) for ref in REFS))
    pairs = {"worst": router.witness}
    if args.ranks:
        pairs["indexed"] = tuple(router.indexed(i) for i in args.ranks)
    else:
        stored = json.loads(WITNESSES.read_bytes())
        for key, j in (("off", 2), ("on", 0)):
            pairs[key] = tuple(decode(t, router.rep) for t in stored[j])
        pairs.update(donors=(set(), set(router.rep)),
                     near=(router.indexed(0), router.indexed(10**12)))
    results = {"proof": router.proof}
    for key, pair in pairs.items():
        results[key], moves = router.between(*pair)
        if args.moves:
            results[key]["moves"] = list(map(sorted, moves))
    require(len(results["worst"]["temporary"]) == router.limit)
    if not args.ranks:
        require(results["off"]["policy"] == 1 and results["on"]["policy"] == 2)
    print(json.dumps(results, sort_keys=True))


if __name__ == "__main__":
    main()
