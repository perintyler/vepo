"""An exact shared selector for every subset of supported newer caller chunks."""

import argparse
import json
from pathlib import Path

from attached_inverse import satisfies
from attached_rules import TRUE
from caller_diagrams import certify, compact, complete, facts
from caller_propagation import PAY
from caller_retention import Retention
from caller_rewards import materialize
from conditional_prices import activated, minimize
from donor_response import labels
from migration_check import require
from order_blocks import Work
from retention_proof import cost, objective
from screened_median import Problem
from source_ordinal import digest


class Selector:
    def __init__(self, seed):
        self.seed = seed
        self.inputs = sorted(seed.newer)
        self.work = Work()
        p = seed.problem
        self.base, prefs, self.weights = objective(p.chunks, p.a.total)
        reference = seed.index.reference
        require(max(reference) < PAY and PAY + len(prefs) < TRUE)
        rows = seed.clauses + [tuple(c) + (PAY+i,) for i, group in enumerate(prefs)
                               for c in group]
        demands = [p.chunks[j][2:4] for j in self.inputs]
        dag, proofs = facts(rows, demands, self.work)
        forced = {t-PAY: u for t, u in proofs.items() if PAY <= t < TRUE}
        hints = json.loads(Path(__file__).with_name("caller_cuts.json").read_bytes())
        guards = activated(dag, proofs, seed, hints, prefs, self.work)
        payment = minimize(dag, guards, forced, self.weights, self.work)
        x = complete(dag, proofs, payment, len(prefs), rows, reference, self.work)
        certify(dag, x, payment, seed.clauses, demands, prefs, forced, guards, self.work)
        self.work.update(guards=len(guards), hints=len(hints), nodes=len(dag.nodes),
                         apply=len(dag.ops))
        outputs = x | {PAY+i: u for i, u in payment.items() if u}
        self.dag, self.roots = compact(dag, outputs)
        self.mapping = digest([self.inputs, self.dag.nodes, sorted(self.roots.items())])

    def model(self, required):
        """One topological pass evaluates all selected switches and payment bits."""
        selected = set(required)
        require(selected <= set(self.inputs))
        value = [False, True]
        for i, lo, hi in self.dag.nodes[2:]:
            value.append(value[hi] if self.inputs[i-1] in selected else value[lo])
        x = {j: value[u] for j, u in self.roots.items() if j < PAY}
        score = self.base + sum(self.weights[j-PAY] for j, u in self.roots.items()
                                if j >= PAY and value[u])
        p = self.seed.problem
        require(all(satisfies(c, x) for c in self.seed.clauses))
        require(cost(p.chunks, p.a.total, x) == score)
        present = labels(p.chunks, x)
        require(all(present[j] for j in selected))
        return score, x


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--keep", type=int, nargs="+", help="zero-based newer caller indices")
    choice.add_argument("--all", action="store_true")
    parser.add_argument("--verify-formatter", action="store_true")
    args = parser.parse_args()
    p = Problem()
    seed = Retention(p)
    chosen = seed.newer if args.all else set(args.keep or [])
    if not chosen <= seed.newer:
        parser.error("unsupported callers " + str(sorted(chosen - seed.newer)))
    selector = Selector(seed)
    loss, x = selector.model(chosen)
    present = labels(p.chunks, x)
    selected = materialize(seed, x, args.verify_formatter)
    print(json.dumps(dict(mapping=selector.mapping, nodes=len(selector.dag.nodes),
                          seed=seed.mapping, population=p.a.total, numerator=loss,
                          mean=loss/p.a.total, required=sorted(chosen), inputs=selector.inputs,
                          retained=sorted(j for j in seed.newer if present[j]),
                          inference=p.inference, parsing=seed.parsing, proof=seed.proof,
                          work=selector.work, selected=selected), sort_keys=True))


if __name__ == "__main__":
    main()
