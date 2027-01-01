"""Translate a maximal caller set to a nearest grounded maximal set."""

import argparse
import json

from attached_inverse import lift, observe
from attached_ordinal import fingerprint
from caller_decoder import Decoder
from caller_frontier import Frontier, tree_order
from caller_projection import Projection, refine
from caller_rewards import materialize
from discover_callers import Inventory
from migration_check import require
from nearest_policy import synthesize
from order_blocks import Work
from policy_graph import relation
from products import bits
from rust_observations import reader
from screened_median import Problem
from source_laws import Grounded
from source_ordinal import digest


class Translator:
    """Compile once for many distinct source ordinals."""

    def __init__(self, original, grounded):
        self.original = original
        self.grounded = grounded
        problem = original.problem
        require(problem is grounded.problem)
        labels = original.older | original.newer
        require(labels == grounded.older | grounded.newer)
        require(set(map(tuple, original.clauses)) <= set(map(tuple, grounded.clauses)))
        observations = {j: tuple(problem.chunks[j][2:4]) for j in sorted(labels)}
        variables = problem.a.source | problem.a.gates.keys()
        self.before = Projection(variables, original.clauses, observations)
        self.after = Projection(variables, grounded.clauses, observations)
        self.labels, weights, first, second = refine(self.before, self.after)
        self.work = {"original": self.before.work, "grounded": self.after.work}

        def stage(name):
            self.work[name] = Work()
            return self.work[name]

        order = tree_order(weights, first+second, stage("ordering"))
        self.mapping = digest(["maximal-v1-low-first", problem.mapping, self.labels,
                               first, second, order])
        self.source = Frontier(order, first, stage("source"))
        self.target = Frontier(order, second, stage("target"))
        solution = synthesize(self.source, self.target, weights, stage("synthesis"))
        graph, self.histogram = relation(self.source, self.target, weights, solution,
                                         stage("verification"))
        del solution
        self.decoder = Decoder(self.source, self.target, graph)
        self.work["decoder"] = self.decoder.work

    def summary(self):
        def representative(b):
            return min(j for j, bit in self.labels.items() if bit == b)

        return dict(mapping=self.mapping, original=self.source.total, grounded=self.target.total,
                    distances=dict(self.histogram), groups=len(self.decoder.order),
                    advance=[representative(b) for b in bits(self.decoder.seed)],
                    schedule=list(map(representative, self.decoder.order)),
                    maximum_extra_depth=max(self.decoder.depths.values()), work=self.work)

    def select(self, ordinal):
        """No physical materialization is required for caller queries."""
        x = self.source.select(ordinal)
        require(self.source.rank(x) == ordinal)
        y = self.decoder.translate(x)
        position = self.target.rank(y)
        require(self.target.select(position) == y)
        old = {j for j, bit in self.labels.items() if x & bit}
        new = {j for j, bit in self.labels.items() if y & bit}
        return old, new, position

    def audit(self, ordinal, verify_formatter=False):
        old, new, position = self.select(ordinal)
        work = Work()
        before = self.before.witness(old, work)
        after = self.after.witness(new, work)
        source = materialize(self.original, before, False)
        target = materialize(self.grounded, after, verify_formatter)
        a = self.grounded.problem.a
        full = lift(a.atlas, {i: after[i] for i in a.source}, a.archive)
        image = observe(a.atlas.paths, a.atlas.materialize(full), work)
        require(fingerprint(image) == target["image"])
        audit = self.grounded.verify(image, after)
        return dict(source_index=ordinal, target_index=position, distance=len(old ^ new),
                    source=source, target=target, retained=sorted(new),
                    removed=sorted(old-new), added=sorted(new-old), recovery=work, audit=audit)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ordinal", type=int, default=0)
    parser.add_argument("--mapping", help="require this ordinal mapping digest")
    parser.add_argument("--verify-formatter", action="store_true")
    args = parser.parse_args()
    try:
        problem = Problem()
        original = Inventory(problem)
        with reader() as binary:
            grounded = Grounded(problem, binary)
            translator = Translator(original, grounded)
            if args.mapping is not None and args.mapping != translator.mapping:
                parser.error("ordinal mapping changed")
            if not 0 <= args.ordinal < translator.source.total:
                parser.error("ordinal outside maximal caller family")
            result = translator.summary()
            result.update(status="optimal", inference=problem.inference, screen=problem.discovery,
                          parsing=grounded.parsing, discovery=grounded.discovery,
                          selected=translator.audit(args.ordinal, args.verify_formatter))
    except OverflowError as exc:
        result = dict(status="unknown", limit=str(exc))
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
