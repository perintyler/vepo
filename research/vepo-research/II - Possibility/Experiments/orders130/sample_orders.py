"""Draw an optimal import order or inspect one proposal at a known index."""

import argparse
from collections import Counter
import json
from pathlib import Path
from random import Random
from types import SimpleNamespace

from dictionaries import source_graph
from guarded_reach import Diagram
from line_edits import read_snapshot
from migration_check import require, verify
from migration_order import Budget, Scheduler
from order_space import OrderSpace
from pair_synthesis import pins
from route_bounds import direct


def select(refs, old, new, plan_record, seed, rank, threshold, trials):
    paths = [p for p in sorted(old.keys() | new.keys()) if old.get(p, b"") != new.get(p, b"")]
    stats = Counter()
    ids, graph, local = source_graph(old, new, stats)
    require(stats["file_bits"] == len(paths))
    t = SimpleNamespace(d=Diagram(len(paths)))
    a = direct(t, graph, local, 0)
    b = direct(t, graph, local, (1 << len(paths))-1)
    budget = Budget()
    if plan_record is None:
        plan = Scheduler(paths, a, b, budget).solve()
    else:
        require(plan_record["refs"] == list(refs))
        plan = plan_record["plan"]
    space = OrderSpace(paths, a, b, plan, threshold)
    result = dict(refs=list(refs), threshold=threshold, proposals=space.size, peak=space.peak)
    if rank is None:
        rank, _, attempts = space.sample(Random(seed), trials)
        result.update(seed=seed, attempts=attempts)
    digits = space.decode(rank)
    accepted = space.accept(digits)
    result.update(rank=rank, accepted=accepted)
    if accepted:
        order = [paths[j.bit_length()-1] for j in digits]
        x = 0
        misses = [0]
        for j in digits:
            x |= j
            misses.append(space.s.cost(x))
        witness = dict(plan, order=order, misses=misses)
        x = verify(paths, a, b, witness, budget.charge)
        observed = direct(t, graph, local, x)
        require(sum(bool(row & x and row & ~x) for row in observed) == space.peak)
        result.update(plan=witness)
    stats.update(roots=len(ids), graph_visits=t.d.visits)
    result.update(observer=stats, certificate_work=budget, space_work=space.work)
    return result


def main(argv=None):
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    pairs = pins()
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--pair", choices=sorted(pairs))
    choice.add_argument("--all", action="store_true")
    choice.add_argument("--refs", nargs=2, metavar=("OLD", "NEW"))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--seed", type=int, default=12901)
    mode.add_argument("--rank", type=int, help="zero-based proposal index, may be rejected")
    parser.add_argument("--plans", type=Path, help="trusted plans to verify instead of solving")
    parser.add_argument("--threshold", type=int, default=17, help="subset table limit from 0 to 17")
    parser.add_argument("--trials", type=int, default=64)
    args = parser.parse_args(argv)
    if args.all and args.rank is not None:
        parser.error("select a single pair for rank lookup")
    if not (1 <= args.trials <= 512 and 0 <= args.threshold <= 17):
        parser.error("expected 1..512 trials and 0..17 table limit")
    if args.pair:
        pairs = {args.pair: pairs[args.pair]}
    if args.refs:
        pairs = {"custom": args.refs}
    sources, output = {}, {}
    try:
        saved = json.loads(args.plans.read_bytes()) if args.plans else None
        if args.plans and not isinstance(saved, dict):
            raise ValueError("expected plans keyed by pair")
        for name, refs in pairs.items():
            for ref in refs:
                if ref not in sources:
                    sources[ref] = read_snapshot(ref)
            record = None
            if saved is not None:
                record = saved[name]
                require(isinstance(record, dict))
            output[name] = select(refs, sources[refs[0]], sources[refs[1]], record,
                                  args.seed, args.rank, args.threshold, args.trials)
    except (ValueError, TypeError, KeyError, IndexError, OverflowError) as error:
        parser.error(str(error))
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
