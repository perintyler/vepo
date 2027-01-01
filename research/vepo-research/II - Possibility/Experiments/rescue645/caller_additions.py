"""Choose a largest fixed bundle addable to every event caller vector."""

from functools import cache

from caller_frontier import Frontier, tree_order
from caller_projection import Projection, refine
from migration_check import require
from order_blocks import Work
from products import bits


def allowed(edges, mask):
    return all(edge & ~mask for edge in edges)


def restrictions(weights, original, restricted, work):
    """An old forbidden set can be completed by any feasible residual."""
    singletons = set(restricted)
    missing = sum(b for b in weights if b in singletons)
    conflicts = set()
    for edge in original:
        work.charge("subsets", len(restricted))
        if allowed(restricted, edge & ~missing):
            require(edge & missing)
            conflicts.add(edge & missing)
    kept = []
    for c in sorted(conflicts, key=lambda u: (u.bit_count(), u)):
        work.charge("minimal", len(kept))
        if allowed(kept, c):
            kept.append(c)
    return missing, kept


def largest(weights, missing, edges, work):
    """Optimize positive group sizes on the maximal antichain and count ties."""
    if not missing:
        return 0, 1, 0, 1
    order = tree_order({b: weights[b] for b in bits(missing)}, edges, work)
    frontier = Frontier(order, edges, work)

    @cache
    def visit(u):
        work.charge("best", 1, 200000)
        if u == 1:
            return 0, 1, 0
        i, low, high = frontier.dag.nodes[u]
        choices = []
        if low:
            choices.append(visit(low))
        if high:
            gain, count, mask = visit(high)
            bit = order[i-1]
            choices.append((gain+weights[bit], count, mask | bit))
        best = max(gain for gain, _, _ in choices)
        ties = sum(n for gain, n, _ in choices if gain == best)
        return best, ties, min(v for gain, _, v in choices if gain == best)

    result = visit(frontier.root)
    visit.cache_clear()
    frontier.rank(result[2])
    return *result, frontier.total


class Additions:
    def __init__(self, variables, rows, event, observations):
        self.original = Projection(variables, rows, observations)
        self.restricted = Projection(variables, list(rows)+list(event), observations)
        self.labels, self.weights, self.left, self.right = refine(self.original, self.restricted)
        self.work = Work()
        missing, edges = restrictions(self.weights, self.left, self.right, self.work)
        self.unavailable = self.decode(missing)
        gain, self.ties, self.mask, self.maximal = largest(self.weights, missing, edges, self.work)
        self.bundle = self.decode(self.mask)
        require(gain == len(self.bundle))

    def decode(self, mask):
        return {j for j, b in self.labels.items() if mask & b}

    def complete(self, edges, mask):
        require(allowed(edges, mask))
        for b in self.weights:
            self.work.charge("complete", len(edges))
            if allowed(edges, mask | b):
                mask |= b
        return mask

    def example(self):
        """Choose one maximal affected vector and implement an augmented superset."""
        source = self.complete(self.right, 0)
        target = self.complete(self.left, source | self.mask)
        require(not source & self.mask and (source | self.mask) & ~target == 0)
        return (self.restricted.witness(self.decode(source), self.work),
                self.original.witness(self.decode(target), self.work))
