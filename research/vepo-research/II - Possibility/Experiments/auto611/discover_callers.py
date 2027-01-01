"""Discover optimal caller retention policies directly from either donor."""

import argparse
from fractions import Fraction
import json

from all_callers import Selector
from all_rewards import Optimizer
from call_inventory import discover
from caller_rewards import materialize
from demand_learning import synthesize
from migration_check import require
from order_blocks import Work
from retention_proof import objective
from screened_median import Problem
from source_ordinal import digest


class Inventory:
    def __init__(self, problem):
        self.problem = problem
        self.parsing = Work()
        self.newer, self.older = set(), set()
        self.records, extra = discover(problem, self.parsing, self.newer, self.older)
        self.clauses = problem.clauses + extra


class LearnedSelector(Selector):
    """Reuse the checked query interface with a fully synthesized policy."""

    def __init__(self, inventory, donor):
        require(donor in ("old", "new"))
        self.seed = inventory
        self.inputs = sorted(inventory.newer if donor == "new" else inventory.older)
        self.work = Work()
        p = inventory.problem
        self.base, prefs, self.weights = objective(p.chunks, p.a.total)
        variables = p.a.source | p.a.gates.keys()
        demands = [p.chunks[j][2:4] for j in self.inputs]
        self.dag, self.roots = synthesize(variables, inventory.clauses, demands,
                                          prefs, self.weights, self.work)
        self.mapping = digest([self.inputs, self.dag.nodes, sorted(self.roots.items())])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--donor", choices=["old", "new"], required=True)
    parser.add_argument("--per-byte", type=Fraction, default=Fraction(0))
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--keep", type=int, nargs="+", default=[])
    choice.add_argument("--all", action="store_true")
    parser.add_argument("--verify-formatter", action="store_true")
    args = parser.parse_args()
    if args.per_byte < 0:
        parser.error("rewards must be nonnegative")
    p = Problem()
    inventory = Inventory(p)
    selector = LearnedSelector(inventory, args.donor)
    mandatory = selector.inputs if args.all else sorted(set(args.keep))
    if set(mandatory) - set(selector.inputs):
        parser.error("unsupported caller for this donor")
    engine = Optimizer(selector)
    rewards = {j: args.per_byte*p.chunks[j][4] for j in selector.inputs}
    objective_value, loss, x, retained = engine.optimize(rewards, mandatory)
    result = materialize(inventory, x, args.verify_formatter)
    result.update(objective=str(objective_value), mean=loss/p.a.total, numerator=loss,
                  voters=p.a.total, retained=sorted(retained), domain=selector.inputs,
                  mandatory=mandatory, donor=args.donor, per_byte=str(args.per_byte),
                  selector=selector.mapping, mapping=engine.mapping, work=engine.work,
                  nodes=len(selector.dag.nodes), compilation=selector.work,
                  inference=p.inference, parsing=inventory.parsing, screen=p.discovery)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
