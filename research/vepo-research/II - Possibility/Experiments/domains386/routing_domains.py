"""Certify all difference domains for direct two-file navigation."""

import argparse
from collections import Counter
import json
from pathlib import Path

from detour import Detour, HINTS, library, mask_table, project, splice, valid
from detour_bounds import decode
from line_edits import read_snapshot
from migration_check import require
from order_blocks import Work
from splice_proof import discover, files
from visit_route import REFS


PAIRS = Path(__file__).with_name("domain_pairs.json")


def isolated(router, left, right, work):
    """Check a wide two-model face using the original clauses."""
    for state in (left, right):
        require(state <= router.rep.keys() and valid(state, router.clauses))
        require(router.expand({router.rep[i] for i in state}) == state)
    delta = left ^ right
    support = sorted({router.rep[i] for i in delta})
    require(len(support) <= 16 and files(support, router.labels) > 2)
    incident = [c for c in router.clauses if any(abs(x) in delta for x in c)]
    reads = sum(map(len, incident))
    for mask in range(1, (1 << len(support)) - 1):
        work.charge("witness", reads)
        change = {i for j, i in enumerate(support) if mask >> j & 1}
        require(not valid(left ^ router.expand(change), incident))
    return frozenset(support)


def signatures(basis, work):
    """Enumerate inclusion-minimal sets meeting all basis supports."""
    result = [frozenset()]
    for edge in basis:
        work.charge("terms", len(edge) * len(result), 100000)
        options = {s | {i} for i in edge for s in result}
        work.charge("subset", len(options)**2)
        result = []
        for option in sorted(options, key=lambda t: (len(t), sorted(t))):
            if not any(s <= option for s in result):
                result.append(option)
    return result


class Domains(Detour):
    def __init__(self, old, new):
        super().__init__(old, new)
        self.work = Work()
        pairs = json.loads(PAIRS.read_bytes())
        require(len(pairs) == 7)
        self.basis = []
        for x, y in pairs:
            edge = isolated(self, decode(x, self.rep), decode(y, self.rep), self.work)
            require(all(not (edge <= s or s <= edge) for s in self.basis))
            self.basis.append(edge)
        tests = discover(self.labels, self.rules, self.work, width=2, hints=HINTS,
                         forbidden=self.basis, augment=True)
        self.menu = [t for t in library(self.labels, self.labels, tests)
                     if files(t, self.labels) <= 2]
        self.masks = mask_table(self.labels, self.menu)
        self.signatures = signatures(self.basis, self.work)
        self.proof = dict(supports=list(map(sorted, self.basis)), groups=len(tests),
                          sizes=Counter(map(len, self.signatures)), work=self.work)

    def obstruction(self, allowed):
        """Return a refuting pair index or None for a certified domain."""
        require(allowed <= self.labels.keys())
        return next((j for j, edge in enumerate(self.basis) if edge <= allowed), None)

    def between(self, start, end):
        require((start | end) <= self.rep.keys())
        a, b = [{self.rep[i] for i in s} for s in (start, end)]
        require(self.expand(a) == start and self.expand(b) == end)
        require(valid(start, self.clauses) and valid(end, self.clauses))
        j = self.obstruction(a ^ b)
        if j is not None:
            return dict(domain_safe=False, witness=j), None
        changed, rows = project(a, b, self.rules)
        steps = splice(changed, rows, self.labels, self.menu, self.masks, Work(), width=2)
        moves = [self.expand(t) for t in steps]
        result = self.verify(start, end, moves)
        require(not result["temporary"])
        return dict(result, domain_safe=True), moves


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allow", nargs="*", type=int, metavar="REP")
    parser.add_argument("--signatures", action="store_true")
    parser.add_argument("--ranks", nargs=2, type=int)
    parser.add_argument("--moves", action="store_true")
    args = parser.parse_args()
    router = Domains(*(read_snapshot(ref) for ref in REFS))
    result = dict(router.proof)
    if args.allow is not None:
        witness = router.obstruction(set(args.allow))
        result.update(domain_safe=witness is None, witness=witness)
    if args.signatures:
        result["signatures"] = list(map(sorted, router.signatures))
    if args.ranks:
        record, moves = router.between(*(router.indexed(i) for i in args.ranks))
        if args.moves and moves is not None:
            record["moves"] = list(map(sorted, moves))
        result["pair"] = record
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
