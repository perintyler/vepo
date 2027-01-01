"""Optimize an attached Vepo image with declaration and import path checks."""

import json

from attached_inverse import lift, observe
from attached_ordinal import fingerprint
from caller_rewards import materialize
from migration_check import require
from mixed_callers import arguments, choose
from order_blocks import Work
from residual_search import Infeasible
from rust_observations import reader
from screened_median import Problem
from source_laws import Grounded
from switch_reduction import reduced_maximum


def solve(parser, args, overrides, inventory):
    p = inventory.problem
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
                  work=work, inference=p.inference, parsing=inventory.parsing,
                  screen=p.discovery, discovery=inventory.discovery)
    try:
        objective, raw, x, actual = choose(inventory, rewards, args.keep, args.omit,
                                           work=work, optimizer=reduced_maximum)
    except Infeasible:
        return dict(result, status="infeasible")
    selected = materialize(inventory, x, args.verify_formatter)
    a = p.a
    full = lift(a.atlas, {i: x[i] for i in a.source}, a.archive)
    image = observe(a.atlas.paths, a.atlas.materialize(full), work)
    require(fingerprint(image) == selected["image"])
    audit = inventory.verify(image, x)
    return dict(result, status="optimal", objective=str(objective), numerator=raw,
                mean=raw/p.a.total, retained=sorted(actual), selected=selected, audit=audit)


def main():
    parser, args, overrides = arguments(__doc__)
    try:
        p = Problem()
        with reader() as binary:
            result = solve(parser, args, overrides, Grounded(p, binary))
    except OverflowError as exc:
        result = dict(status="unknown", limit=str(exc))
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
