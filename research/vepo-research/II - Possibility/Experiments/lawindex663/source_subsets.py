"""Index all groundings preserving positive caller requests on the pinned revisions."""

import argparse
import json

from caller_projection import Projection
from law_index import LawIndex
from law_projection import complete
from line_edits import read_snapshot
from migration_check import require
from repair_rules import labels, valid
from rust_observations import reader
from source_laws import Grounded
from source_ordinal import digest
from source_space import SourceSpace
from visit_route import REFS


def run(problem, inventory, request, rank, unrestricted):
    variables = problem.a.source | problem.a.gates.keys()
    observed = {j: tuple(problem.chunks[j][2:4]) for j in sorted(inventory.older | inventory.newer)}
    rows = list(map(tuple, inventory.clauses))
    split = len(rows)-inventory.discovery["extra"]
    require(0 <= split <= len(rows))
    fixed = rows[:split]+problem.guards
    index = LawIndex(variables, fixed, rows[split:], observed)
    p = index.projection
    minimum = index.optimum([1]*len(index.options))
    menu = index if unrestricted else minimum
    summary = dict(revisions=REFS, mapping=digest([problem.mapping, fixed, index.options,
                                                   sorted(observed.items())]),
                   variables=len(variables), callers=len(observed), options=index.options,
                   cuts=sorted(sorted(cut) for cut in index.cuts), free=len(index.free),
                   count=index.count, minimum=minimum.cost, ties=minimum.count,
                   discovery=problem.discovery, parsing=inventory.parsing,
                   grounding=inventory.discovery, full=p.full.work, weak=p.weak.work,
                   batches=p.work, resolution=p.resolution, index=index.work,
                   request=sorted(request), rank=rank, unrestricted=unrestricted)
    if not 0 <= rank < menu.count or not request <= observed.keys():
        return dict(summary, status="invalid query")
    selected = menu.select(rank)
    require(menu.rank(selected) == rank)
    reduced = Projection(variables, sorted(p.base | {index.options[i] for i in selected}), observed)
    x = complete(reduced, request)
    summary.update(selected=sorted(selected), ordinal=index.rank(selected), reduced=reduced.work)
    if x is None:
        require(complete(p.full, request) is None)
        return dict(summary, status="infeasible")
    y = index.lift(selected, x)
    active = labels(y, observed)
    require(request <= active == labels(x, observed) and valid(y, fixed))
    _, audit = problem.audit(inventory, y)
    summary.update(status="verified", retained=sorted(active), source=audit,
                   omitted_violations=[i for i, row in enumerate(index.options)
                                       if not valid(x, [row])],
                   active=sorted(i for i in y if y[i]),
                   changes=sorted(i for i in x if x[i] != y[i]))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rank", type=int, default=0, help="zero-based law subset rank")
    parser.add_argument("--all", action="store_true", help="rank all sufficient subsets")
    parser.add_argument("--request", nargs="+", type=int, default=[], help="required caller IDs")
    args = parser.parse_args()
    try:
        old, new = map(read_snapshot, REFS)
        with reader() as binary:
            problem = SourceSpace(old, new, binary)
            answer = run(problem, Grounded(problem, binary), set(args.request), args.rank, args.all)
    except OverflowError as exc:
        answer = dict(status="unknown", limit=str(exc))
    print(json.dumps(answer, sort_keys=True))


if __name__ == "__main__":
    main()
