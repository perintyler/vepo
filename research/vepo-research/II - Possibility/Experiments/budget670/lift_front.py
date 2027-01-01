"""Pareto repair plans with exact support tests and random access to every tie."""

from collections import Counter, defaultdict
from itertools import combinations
from math import prod
from typing import NamedTuple

from lift_constraints import BYTE, FLIP, PATH, components, constraints, reachable, restrict
from migration_check import require
from order_blocks import Work


ZERO = (0, 0, 0)


def add(a, b):
    return tuple(x+y for x, y in zip(a, b, strict=True))


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def support(cost, points, work):
    """Find a strictly positive normal, possibly in the interior of a face."""
    vectors = [tuple(i-j for i, j in zip(other, cost, strict=True))
               for other in points if other != cost] + [PATH, BYTE, FLIP]
    result = ZERO
    for a, b in combinations(vectors, 2):
        work.charge("geometry", len(vectors))
        ray = tuple(a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3))
        if sum(ray) == 0:
            continue
        if sum(ray) < 0:
            ray = tuple(-i for i in ray)
        if all(dot(ray, v) >= 0 for v in vectors):
            result = add(result, ray)
        if min(result) > 0:
            return result
    return None


class Plan(NamedTuple):
    cost: tuple
    count: int
    fixed: frozenset
    children: tuple
    alternative: bool

    def select(self, rank):
        require(type(rank) is int and 0 <= rank < self.count)
        stack = [(self, rank)]
        selected = set()
        while stack:
            node, k = stack.pop()
            selected.update(node.fixed)
            for child in node.children:
                if node.alternative:
                    if k < child.count:
                        stack.append((child, k))
                        break
                    k -= child.count
                else:
                    k, i = divmod(k, child.count)
                    stack.append((child, i))
        return frozenset(selected)


def compile_plans(rows, costs, work):
    def make(price, fixed, children, alternative=False):
        work.charge("terms", 1, 150000)
        work.charge("arcs", len(children), 400000)
        work.charge("cells", len(fixed)+3, 2000000)
        count = (sum if alternative else prod)(child.count for child in children)
        return Plan(price, count, fixed, tuple(children), alternative)

    empty = frozenset()
    unit = make(ZERO, empty, [])
    memo = {}

    def pareto(nodes):
        by = defaultdict(list)
        for node in nodes:
            work.charge("combinations", 1, 200000)
            by[node.cost].append(node)
        result = {}
        for cost, group in by.items():
            work.charge("pareto", len(by))
            if any(other != cost and all(i <= j for i, j in zip(other, cost)) for other in by):
                continue
            result[cost] = group[0] if len(group) == 1 else make(cost, empty, group, True)
        return result

    def assign(current, pins, depth):
        if depth > 400:
            raise OverflowError("repair depth")
        state = restrict(current, pins, work)
        if state is None:
            return {}
        fixed, residual = state
        child = visit(reachable(residual, work), depth+1)
        if not fixed:
            return child
        price = tuple(sum(costs[i][k] for i in fixed) for k in range(3))
        return {add(price, p): make(add(price, p), fixed, [node]) for p, node in child.items()}

    def visit(current, depth):
        if current not in memo:
            work.charge("states", 1, 150000)
            work.charge("cells", sum(map(len, current)), 2000000)
            memo[current] = branch(current, depth)
        return memo[current]

    def branch(current, depth):
        wrong = [row for row in current if min(row) > 0]
        if not wrong:
            return {ZERO: unit}
        parts = list(components(current, work))
        if len(parts) > 1:
            result = {ZERO: unit}
            for part in parts:
                child = visit(part, depth+1)
                result = pareto(make(add(a, b), empty, [u, v])
                                for a, u in result.items() for b, v in child.items())
            return result
        clause = min(wrong, key=lambda row: (len(row), sorted(row)))
        frequency = Counter(i for row in wrong for i in row)
        pivot = min(clause, key=lambda i: (-frequency[i], i))
        children = [assign(current, {t}, depth) for t in (pivot, -pivot)]
        return pareto(node for child in children for node in child.values())

    if empty in rows:
        return {}
    rows = reachable(rows, work)
    try:
        return assign(rows, {t for row in rows if len(row) == 1 for t in row}, 0)
    except RecursionError as exc:
        raise OverflowError("repair recursion") from exc


class LiftFront:
    def __init__(self, model, rows, observed, chunks):
        self.work = Work()
        cnf, costs = constraints(model, rows, observed, chunks, self.work)
        self.variables = frozenset(model)
        self.plans = compile_plans(cnf, costs, self.work)

    def best(self, limits=(None, None, None)):
        require(len(limits) == 3 and all(v is None or type(v) is int and v >= 0 for v in limits))
        feasible = [c for c in self.plans if all(b is None or x <= b for x, b in zip(c, limits))]
        return min(feasible, key=lambda c: (c[1], c[0], c[2]), default=None)

    def mask(self, cost, rank=0):
        require(cost in self.plans)
        return self.plans[cost].select(rank) & self.variables
