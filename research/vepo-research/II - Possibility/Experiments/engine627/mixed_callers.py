"""Select a screened Vepo image with signed rewards for callers from both donors."""

import argparse
from fractions import Fraction
import json
from math import lcm

from caller_rewards import materialize
from discover_callers import Inventory
from donor_response import labels
from migration_check import require
from order_blocks import Work
from residual_search import Infeasible
from retention_proof import cost
from screened_median import Problem
from weighted_buckets import optimize


def choose(inventory, rewards, required=(), forbidden=(), *, work=None, optimizer=optimize):
    """Minimize mean labelled byte loss minus all actual caller rewards."""
    if work is None:
        work = Work()
    on, off = set(required), set(forbidden)
    domain = inventory.older | inventory.newer
    require(on | off | rewards.keys() <= domain)
    require(all(type(j) is int for j in on | off | rewards.keys()))
    require(all(type(v) in (int, Fraction) for v in rewards.values()))
    if on & off:
        raise Infeasible()
    p = inventory.problem
    votes = p.a.total
    scale = lcm(*(v.denominator for v in rewards.values()))
    pairs = [tuple(row[2:4]) for row in p.chunks]
    rows = inventory.clauses + [(t,) for j in sorted(on) for t in pairs[j]]
    rows.extend(tuple(-t for t in pairs[j]) for j in sorted(off))
    weights = [votes*int(scale*rewards.get(i, 0)) + scale*b*(2*v-votes)
               for i, (_, _, _, _, b, v) in enumerate(p.chunks)]
    variables = p.a.source | p.a.gates.keys()
    best, x = optimizer(variables, rows, pairs, weights, work)

    present = labels(p.chunks, x)
    actual = {i for i in domain if present[i]}
    require(on <= actual and not off & actual)
    raw = cost(p.chunks, votes, x)
    objective = Fraction(raw, votes) - sum(rewards.get(j, 0) for j in actual)
    baseline = sum(b*v for _, _, _, _, b, v in p.chunks)
    require(objective == Fraction(scale*baseline-best, scale*votes))
    return objective, raw, x, actual


def arguments(description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--keep", type=int, nargs="+", default=[])
    parser.add_argument("--omit", type=int, nargs="+", default=[])
    parser.add_argument("--per-byte", type=Fraction, default=Fraction(0))
    parser.add_argument("--reward", action="append", default=[], metavar="INDEX=AMOUNT",
                        help="replace the entire reward of one caller, including penalties")
    parser.add_argument("--verify-formatter", action="store_true")
    args = parser.parse_args()
    overrides = {}
    for item in args.reward:
        try:
            index, value = item.split("=")
            overrides[int(index)] = Fraction(value)
        except (ValueError, ZeroDivisionError):
            parser.error("expected a chunk index and rational reward separated by =")
    return parser, args, overrides


def main():
    parser, args, overrides = arguments(__doc__)
    p = Problem()
    inventory = Inventory(p)
    domain = inventory.older | inventory.newer
    unknown = (set(args.keep + args.omit) | overrides.keys()) - domain
    if unknown:
        parser.error("unsupported callers " + str(sorted(unknown)))
    rewards = {j: overrides.get(j, args.per_byte*p.chunks[j][4]) for j in domain}
    work = Work()
    result = dict(required=sorted(set(args.keep)), forbidden=sorted(set(args.omit)),
                  overrides={j: str(v) for j, v in overrides.items()},
                  per_byte=str(args.per_byte), voters=p.a.total, problem=p.mapping,
                  older=sorted(inventory.older), newer=sorted(inventory.newer),
                  work=work, inference=p.inference, parsing=inventory.parsing, screen=p.discovery)
    try:
        objective, raw, x, actual = choose(inventory, rewards, args.keep, args.omit, work=work)
    except Infeasible:
        result.update(status="infeasible")
    except OverflowError as exc:
        result.update(status="unknown", limit=str(exc))
    else:
        result.update(status="optimal", objective=str(objective), numerator=raw,
                      mean=raw/p.a.total, retained=sorted(actual),
                      selected=materialize(inventory, x, args.verify_formatter))
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
