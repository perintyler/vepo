"""Rank sufficient subsets of grounding clauses, with optional signed costs."""

from collections import defaultdict
from math import prod

from law_projection import LawProjection, complete
from migration_check import require
from order_blocks import Work
from repair_rules import labels, valid


def components(cuts):
    adjacent = defaultdict(list)
    for edge in cuts:
        for i in edge:
            adjacent[i].append(edge)
    seen = set()
    for i in sorted(adjacent):
        if i in seen:
            continue
        stack, group, rows = [i], set(), set()
        while stack:
            j = stack.pop()
            if j in seen:
                continue
            seen.add(j)
            group.add(j)
            for edge in adjacent[j]:
                if edge not in rows:
                    rows.add(edge)
                    stack.extend(edge)
        yield sorted(group), rows


class Choices:
    """Disjoint local menus, followed by any unconstrained zero-cost options."""

    def __init__(self, menus, free, forced=(), cost=None):
        self.menus = menus
        self.free = free
        self.forced = frozenset(forced)
        self.cost = cost
        self.count = prod(len(values) for _, values in menus) << len(free)

    def select(self, rank):
        require(type(rank) is int and 0 <= rank < self.count)
        result = set(self.forced)
        for _, values in self.menus:
            rank, i = divmod(rank, len(values))
            result.update(values[i])
        result.update(j for k, j in enumerate(self.free) if rank >> k & 1)
        return frozenset(result)

    def rank(self, selected):
        require(isinstance(selected, (set, frozenset)) and all(type(i) is int for i in selected))
        rank = sum(1 << k for k, j in enumerate(self.free) if j in selected)
        for group, values in reversed(self.menus):
            rank = rank*len(values) + values.index(group.intersection(selected))
        require(self.select(rank) == selected)
        return rank


class LawIndex(Choices):
    """Identifiers are zero-based indices into the sorted optional clauses."""

    def __init__(self, variables, fixed, extra, observed):
        self.projection = LawProjection(variables, fixed, extra, observed)
        self.options = self.projection.options
        self.cuts = self.projection.cuts
        self.work = Work()
        menus = []
        support = set()
        for group, rows in components(self.cuts):
            self.work.charge("local", 1 << len(group), 200000)
            self.work.charge("cells", len(group) << len(group), 2000000)
            self.work.charge("hits", sum(map(len, rows)) << len(group))
            support.update(group)
            choices = []
            for mask in range(1 << len(group)):
                take = frozenset(i for k, i in enumerate(group) if mask >> k & 1)
                if all(take & row for row in rows):
                    choices.append(take)
            require(choices)
            menus.append((frozenset(group), choices))
        super().__init__(menus, sorted(set(range(len(self.options))) - support))

    def optimum(self, costs):
        """Minimize additive costs. Retain every tie, including redundant laws."""
        require(len(costs) == len(self.options) and all(type(c) is int for c in costs))
        forced = {i for i in self.free if costs[i] < 0}
        free = [i for i in self.free if costs[i] == 0]
        total = sum(costs[i] for i in forced)
        menus = []
        for group, values in self.menus:
            scores = [sum(costs[i] for i in take) for take in values]
            best = min(scores)
            total += best
            menus.append((group, [take for take, score in zip(values, scores, strict=True)
                                  if score == best]))
        return Choices(menus, free, forced, total)

    def lift(self, selected, model):
        """Return a fully grounded model retaining at least the active callers."""
        self.rank(selected)
        p = self.projection
        require(model.keys() == p.variables and all(type(b) is bool for b in model.values()))
        require(valid(model, p.base) and valid(model, [self.options[i] for i in selected]))
        requested = labels(model, p.observed)
        result = complete(p.full, requested)
        require(result is not None and requested <= labels(result, p.observed))
        return result
