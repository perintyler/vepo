"""Optimize labelled byte loss with declaration and explicit provider screens."""

import argparse
import json

from attached_ordinal import Attached, fingerprint
from byte_median import CUT, Medians, PATH, variants
from line_edits import read_snapshot
from migration_check import require
from occurrence_counts import frequencies
from order_blocks import Work
from ordinal_diagram import address
from overlap_cover import certify
from preference_cores import soft
from rust_screen import Screen
from source_ordinal import digest
from visit_route import REFS


class Problem:
    """Keep votes on the entire original population. Only candidates face screens."""

    def __init__(self):
        self.old, self.new = map(read_snapshot, REFS)
        self.a = Attached(self.old, self.new)
        self.projections = variants(self.a)
        self.chunks, self.inference = frequencies(self.a)
        self.discovery = Work()
        self.screen = Screen(self.a, self.chunks, self.old, self.new, self.discovery)
        self.clauses = self.a.clauses + [CUT] + self.screen.imports + self.screen.collisions
        self.mapping = digest(["screen-v1", self.a.mapping, self.chunks, self.clauses])


class ScreenedMedians(Medians):
    """Use the same validated rank/select operations with a stronger loss certificate."""

    def __init__(self, problem):
        self.a = problem.a
        self.clauses = problem.clauses
        self.chunks = problem.chunks
        self.inference = problem.inference
        self.work = Work()
        votes = self.a.total
        base = sum(b * min(v, votes-v) for _, _, _, _, b, v in self.chunks)
        strict = [row for row in self.chunks if 2*row[-1] != votes]
        weights = [b * abs(votes-2*v) for _, _, _, _, b, v in strict]
        prefs = [soft(r, g, 2*v > votes) for _, _, r, g, _, v in strict]
        variables = self.a.source | self.a.gates.keys()
        result = certify(variables, self.clauses, prefs, weights, self.work)
        self.groups, penalty, self.lost, self.fixed, self.index = result
        self.count = self.index[0]
        self.loss = base + penalty
        self.mapping = digest(["screened-median-v1", problem.mapping,
                               sorted(self.fixed.items()), [v for v, _ in self.index[1]]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ordinal", type=int, default=0)
    parser.add_argument("--verify-formatter", action="store_true")
    args = parser.parse_args()
    problem = Problem()
    index = ScreenedMedians(problem)
    files, model = index.select(args.ordinal)
    require(index.rank(files) == args.ordinal)
    a = problem.a
    global_rank = a.rank(files)
    require(a.select(global_rank) == (files, model))
    for k in {0, index.count - 1, 10**12}:
        require(index.rank(index.select(k)[0]) == k)
    work = Work()
    x = index.fixed | address(index.index, args.ordinal, work)
    matched = problem.screen.verify(files, x, work)
    formatter = None
    if args.verify_formatter:
        from median_format import check
        formatter = check(problem.projections, PATH, files)
    print(json.dumps(dict(mapping=index.mapping, problem=problem.mapping,
                          imports=len(problem.screen.imports), collisions=len(problem.screen.collisions),
                          optimal=index.count, population=a.total, total_loss=index.loss,
                          mean=index.loss/a.total, conflicts=index.groups, losses=index.lost,
                          inference=index.inference, discovery=problem.discovery, search=index.work,
                          verification=work, matched=matched, ordinal=args.ordinal,
                          attached_ordinal=global_rank, image=fingerprint(files),
                          paths=len(files), size=sum(map(len, files.values())), formatter=formatter),
                     sort_keys=True))


if __name__ == "__main__":
    main()
