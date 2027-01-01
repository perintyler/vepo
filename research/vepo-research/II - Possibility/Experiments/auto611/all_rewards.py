"""Select a minimum-loss program under mandatory callers and retention rewards."""

import argparse
from collections import Counter
from fractions import Fraction
import json
from math import lcm

from all_callers import Selector
from caller_propagation import PAY
from caller_retention import Retention
from caller_rewards import materialize
from donor_response import labels
from migration_check import require
from order_blocks import Work
from scalar_costs import Scalar
from screened_median import Problem
from source_ordinal import digest


class Optimizer:
    def __init__(self, selector):
        self.selector = selector
        self.work = Work()
        self.domain = set(selector.inputs)
        prices = Counter()
        for i, u in selector.roots.items():
            if i >= PAY:
                prices[u] += selector.weights[i-PAY]
        self.diagram = Scalar(selector.dag, prices, selector.base, self.work)
        require(self.diagram.base == selector.model(())[0])
        if hasattr(selector.seed, "index"):
            require(self.diagram.base == selector.seed.index.loss)
        self.mapping = digest([selector.mapping, self.diagram.nodes, self.diagram.root])

    def optimize(self, rewards, required=()):
        """Rewards are nonnegative integers or fractions of a mean labelled byte."""
        required = set(required)
        require(required | rewards.keys() <= self.domain)
        require(all(type(q) in (int, Fraction) and q >= 0 for q in rewards.values()))
        p = self.selector.seed.problem
        ids = self.selector.inputs
        scale = lcm(*(q.denominator for q in rewards.values()))
        gains = [int(scale * rewards.get(j, 0)) * p.a.total for j in ids]
        fixed = sum(1 << k for k, j in enumerate(ids) if j in required)
        value, mask = self.diagram.choose(gains, fixed, scale)
        selected = {j for k, j in enumerate(ids) if mask >> k & 1}
        loss, x = self.selector.model(selected)
        present = labels(p.chunks, x)
        actual = {j for j in ids if present[j]}
        require(required <= selected <= actual)
        require(self.diagram.evaluate(mask) == loss)
        objective = Fraction(loss, p.a.total) - sum(rewards.get(j, 0) for j in actual)
        require(objective == Fraction(value, scale*p.a.total))
        return objective, loss, x, actual


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keep", type=int, nargs="+", default=[])
    parser.add_argument("--per-byte", type=Fraction, default=Fraction(0))
    parser.add_argument("--reward", action="append", default=[], metavar="CALLER=AMOUNT",
                        help="override the total reward for a caller")
    parser.add_argument("--verify-formatter", action="store_true")
    args = parser.parse_args()
    overrides = {}
    for text in args.reward:
        try:
            j, q = text.split("=")
            overrides[int(j)] = Fraction(q)
        except (ValueError, ZeroDivisionError):
            parser.error("expected a caller index and rational reward separated by =")
    if args.per_byte < 0 or any(q < 0 for q in overrides.values()):
        parser.error("rewards must be nonnegative")
    p = Problem()
    seed = Retention(p)
    bad = (set(args.keep) | overrides.keys()) - seed.newer
    if bad:
        parser.error("unsupported callers " + str(sorted(bad)))
    selector = Selector(seed)
    engine = Optimizer(selector)
    rewards = {j: overrides.get(j, args.per_byte*p.chunks[j][4]) for j in engine.domain}
    objective, loss, x, actual = engine.optimize(rewards, args.keep)
    result = materialize(seed, x, args.verify_formatter)
    result.update(objective=str(objective), mean=loss/p.a.total, numerator=loss,
                  voters=p.a.total, retained=sorted(actual), domain=selector.inputs,
                  mandatory=sorted(set(args.keep)), per_byte=str(args.per_byte),
                  overrides={j: str(q) for j, q in overrides.items()},
                  selector=selector.mapping, mapping=engine.mapping, work=engine.work,
                  compilation=selector.work, inference=p.inference, parsing=seed.parsing,
                  screen=p.discovery, proof=seed.proof)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
