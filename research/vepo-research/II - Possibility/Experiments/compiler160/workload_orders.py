"""Compile minimum portfolios and minimax migration orders from Rust revisions."""

import argparse
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
from types import SimpleNamespace

from atomic_groups import Groups
from dictionaries import source_graph
from guarded_reach import Diagram
from line_edits import read_snapshot
from migration_check import require
from migration_order import Budget, Scheduler
from order_blocks import Work
from route_bounds import direct
from products import bits
from workload_geometry import dot, minimum_menu, robust
from workload_paths import Crossings, compile_paths, envelope, ideal_paths


def demands(old, new, stats):
    """Count recognized call occurrences separately at each endpoint."""
    all_calls, cli = Counter(), set()

    def count(path, raw, name):
        all_calls[name] += int(old.get(path) == raw)+int(new.get(path) == raw)
        if path.startswith("crates/vepo-cli/"):
            cli.add(name)

    ids, graph, local = source_graph(old, new, stats, count)
    names = sorted(ids)
    require(all(ids[name] == i for i, name in enumerate(names)))
    weights = [[1]*len(ids), [int(n in cli) for n in names],
               [min(4, (1+all_calls[n]).bit_length()) for n in names]]
    family = SimpleNamespace(d=Diagram(stats["file_bits"]))
    masks = [direct(family, graph, local, x) for x in (0, (1 << stats["file_bits"])-1)]
    stats.update(roots=len(ids), graph_visits=family.d.visits)
    stats["weights"] = list(map(sum, weights))
    return [tuple([m for m, v in zip(arr, row, strict=True) for _ in range(v)]
                  for arr in masks) for row in weights]


def make_profiles(groups, inputs):
    result = []
    for a, b in inputs:
        if len(a) > 65_536:
            raise OverflowError("too many weighted roots")
        _, _, up, down = groups.lift(a, b)
        result.append(Scheduler(groups.ids, up, down, Budget()))
    require(len(result) == 3)
    return result


def materialize(groups, inputs, order):
    """Check costs on original file masks and clauses, including non-menu paths."""
    ids = [b.bit_length()-1 for b in order]
    require(groups.repair(ids) == ids)
    x, rows = 0, [[0] for _ in inputs]
    for i in ids:
        x |= groups.units[i]
        for row, (a, b) in zip(rows, inputs, strict=True):
            row.append(sum(bool(u & x and v & ~x) for u, v in zip(a, b, strict=True)))
    for row, (a, b) in zip(rows, inputs, strict=True):
        groups.realize(ids, a, b, row)
    values = set(zip(*rows, strict=True))
    peaks = sorted(z for z in values if not any(
        z != v and all(x <= y for x, y in zip(z, v)) for v in values))
    return tuple(peaks)


def check_paths(groups, profiles, saved, work):
    core = saved["core"]
    require(type(core) is int and 0 <= core <= groups.universe)
    records = saved["paths"]
    require(isinstance(records, list) and 0 < len(records) <= 256)
    paths = {}
    for item in records:
        ids = item["order"]
        require(isinstance(ids, list) and groups.repair(ids) == ids)
        q = tuple(1 << i for i in ids)
        label = envelope(profiles, q)
        require(label not in paths)
        paths[label] = q
    if core:
        require(Crossings(groups, profiles, work).prove(core, paths))
    else:
        require(len(groups.ids) <= 20)
        require(paths == ideal_paths(groups, profiles, work))
    return paths, core


def solve(groups, inputs, saved=None):
    work = Work()
    profiles = make_profiles(groups, inputs)
    if saved is None:
        paths, core = compile_paths(groups, profiles, work)
    else:
        paths, core = check_paths(groups, profiles, saved, work)
    labels = sorted(paths)
    index, gap, worst = robust(labels, work)
    menu = minimum_menu(labels, work)
    records = []
    for label in labels:
        work.charge("raw", (len(groups.ids)+1)*sum(len(a) for a, b in inputs))
        order = paths[label]
        require(materialize(groups, inputs, order) == label)
        records.append(dict(order=[j.bit_length()-1 for j in order],
                            peaks=[list(z) for z in label]))
    batches = [[groups.paths[i.bit_length()-1] for i in bits(mask)] for mask in groups.units]
    plan = dict(core=core, paths=records, batches=batches, menu=menu,
                robust=index, regret=gap, worst=worst)
    if saved is not None:
        require(json.dumps(saved, sort_keys=True) == json.dumps(plan, sort_keys=True))
    return plan, dict(work=work, profiles=[s.charge.__self__["work"] for s in profiles])


def select(plan, weights):
    require(len(weights) == 3 and all(type(w) is int and w >= 0 for w in weights)
            and sum(weights) > 0)
    def score(i):
        return max(dot(weights, v) for v in plan["paths"][i]["peaks"])
    i = min(plan["menu"], key=score)
    path = plan["paths"][i]
    peak = Fraction(score(i), sum(weights))
    return dict(index=i, peak=[peak.numerator, peak.denominator],
                order=[plan["batches"][j] for j in path["order"]])


def main(argv=None):
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    pairs = json.loads(Path(__file__).with_name("order_pairs.json").read_bytes())
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--all", action="store_true")
    choice.add_argument("--pair", choices=sorted(pairs))
    choice.add_argument("--refs", nargs=2, metavar=("OLD", "NEW"))
    parser.add_argument("--check", type=Path, help="replay saved plans against both revisions")
    parser.add_argument("--mix", nargs=3, type=int, metavar=("UNIFORM", "CLI", "LOG"))
    args = parser.parse_args(argv)
    if args.pair:
        pairs = {args.pair: pairs[args.pair]}
    if args.refs:
        pairs = {"custom": args.refs}
    output = {}
    try:
        records = json.loads(args.check.read_bytes()) if args.check else {}
        for name, refs in pairs.items():
            saved = None
            if args.check:
                require(records[name]["refs"] == refs and isinstance(records[name]["plan"], dict))
                saved = records[name]["plan"]
            old, new = map(read_snapshot, refs)
            stats = Counter()
            inputs = demands(old, new, stats)
            groups = Groups.compile(old, new)
            require(stats["file_bits"] == len(groups.paths))
            plan, costs = solve(groups, inputs, saved)
            result = dict(refs=refs, plan=plan, observer=stats, **costs)
            if args.mix:
                result["selected"] = select(plan, args.mix)
            output[name] = result
    except (KeyError, IndexError, TypeError, ValueError, OverflowError) as error:
        parser.error(str(error))
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
