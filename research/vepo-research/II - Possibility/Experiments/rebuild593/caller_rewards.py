"""Optimize actual caller retention with mandatory requests and optional rewards."""

import argparse
from fractions import Fraction
import json
from math import lcm

from attached_inverse import lift, observe
from attached_ordinal import fingerprint
from byte_median import PATH
from call_inventory import reparse
from caller_branch import Branch, REACH
from caller_retention import Retention
from closure import Work as CutWork, _cut
from donor_response import labels
from migration_check import require
from order_blocks import Work
from screened_median import Problem


def maximize(domain, terms, rewards, required, scale, work):
    """Close a rewarded request set under its mandatory charge vertices."""
    inputs = sorted(domain)
    ids = {j: k for k, j in enumerate(inputs)}
    require(required <= domain and type(scale) is int and scale > 0)
    require(all(v >= 0 for v in rewards.values()))
    require(all(g and g <= domain and v > 0 for g, v in terms.items()))
    gains = [rewards.get(j, 0) for j in inputs] + [-scale*v for v in terms.values()]
    rules = [(-ids[j]-1, k+1) for k, g in enumerate(terms, len(inputs)) for j in sorted(g)]
    on = sum(1 << ids[j] for j in required)
    value, mask, _, pending = _cut(gains, rules, on, 0, work)
    selected = {j for j in inputs if mask >> ids[j] & 1}
    require(not pending and required <= selected)
    require(value == sum(rewards.get(j, 0) for j in selected)
            - scale * sum(v for g, v in terms.items() if g & selected))
    return value, selected


class Synthesis:
    """Compile once. Rewards are rational amounts in mean labelled bytes."""

    def __init__(self, seed):
        self.seed = seed
        self.branches = [Branch(seed, flag) for flag in (False, True)]
        first, second = self.branches
        require(first.domain <= second.domain)
        self.domain = second.domain
        require(all(seed.problem.chunks[j][2] == REACH for j in self.domain - first.domain))

    def optimize(self, rewards, required=()):
        required = set(required)
        require(required | rewards.keys() <= self.domain)
        require(all(type(q) in (int, Fraction) and q >= 0 for q in rewards.values()))
        scale = lcm(*(q.denominator for q in rewards.values()))
        p = self.seed.problem
        gains = {j: int(q * scale) * p.a.total for j, q in rewards.items()}
        flow = CutWork()
        options = []
        for branch in self.branches:
            if required <= branch.domain:
                score, chosen = maximize(branch.domain, branch.terms, gains, required, scale, flow)
                options.append((score, chosen, branch))
        score, chosen, branch = max(options, key=lambda row: row[0])
        loss, x = branch.model(chosen)
        present = labels(p.chunks, x)
        actual = {j for j in self.domain if present[j]}
        require(required <= chosen <= actual)
        require(score == sum(gains.get(j, 0) for j in actual)
                - scale * (loss - self.seed.index.loss))
        objective = Fraction(scale*self.seed.index.loss - score, scale*p.a.total)
        return objective, loss, x, actual, branch.require_reach, flow


def materialize(seed, x, verify_formatter):
    work = Work()
    p = seed.problem
    a = p.a
    full = lift(a.atlas, {j: x[j] for j in a.source}, a.archive)
    image = observe(a.atlas.paths, a.atlas.materialize(full), work)
    ordinal = a.rank(image)
    require(a.select(ordinal) == (image, full))
    matched = p.screen.verify(image, x, work)
    parsed = reparse(image, seed.records, p.chunks, x, work)
    formatter = None
    if verify_formatter:
        from median_format import check
        formatter = check(p.projections, PATH, image)
    return dict(ordinal=ordinal, image=fingerprint(image), paths=len(image),
                size=sum(map(len, image.values())), matched=matched, inventory=parsed,
                formatter=formatter, verification=work)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keep", type=int, nargs="+", default=[])
    parser.add_argument("--per-byte", type=Fraction, default=Fraction(0))
    parser.add_argument("--reward", action="append", default=[], metavar="CALLER=AMOUNT",
                        help="override the entire reward for a caller")
    parser.add_argument("--verify-formatter", action="store_true")
    args = parser.parse_args()
    overrides = {}
    for text in args.reward:
        try:
            key, raw = text.split("=")
            overrides[int(key)] = Fraction(raw)
        except (ValueError, ZeroDivisionError):
            parser.error("expected a caller index and rational reward separated by =")
    if args.per_byte < 0 or any(q < 0 for q in overrides.values()):
        parser.error("rewards must be nonnegative")
    p = Problem()
    seed = Retention(p)
    engine = Synthesis(seed)
    bad = (set(args.keep) | overrides.keys()) - engine.domain
    if bad:
        parser.error("unsupported callers " + str(sorted(bad)))
    rewards = {j: overrides.get(j, p.chunks[j][4] * args.per_byte) for j in engine.domain}
    obj, loss, x, active, constrained, flow = engine.optimize(rewards, args.keep)
    result = materialize(seed, x, args.verify_formatter)
    result.update(objective=str(obj), mean=loss/p.a.total, numerator=loss,
                  voters=p.a.total, retained=sorted(active), domain=sorted(engine.domain),
                  mandatory=sorted(set(args.keep)), per_byte=str(args.per_byte),
                  overrides={j: str(q) for j, q in overrides.items()},
                  constrained=constrained, reachable=not x[-REACH],
                  flow_calls=flow.subproblems, arc_visits=flow.arc_visits,
                  branches=[dict(mapping=b.mapping, terms=len(b.terms),
                                 inputs=len(b.domain), work=b.work) for b in engine.branches],
                  inference=p.inference, screen=p.discovery, parsing=seed.parsing, proof=seed.proof)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
