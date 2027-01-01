from lift_front import Plan,components,reachable,restrict
from collections import Counter, defaultdict
from math import prod

ZERO=0,0,0,0
def add(a,b):
    return a[0]+b[0],a[1]+b[1],a[2]+b[2],a[3]|b[3]
def price(c,x):
    return c[0]+(c[3]&~x).bit_count(),c[1],c[2]
def beats(a,b):
    return a!=b and all(x<=y for x,y in zip(a,b))
def prunes(a,b):
    return beats(price(a,b[3]),b[:3])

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
        if len(by)>1:work.charge('nontrivial',len(by)**2)
        result = {}
        for cost, group in by.items():
            work.charge("pareto", len(by))
            if any(prunes(other,cost) for other in by):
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
        price=ZERO
        for i in fixed:price=add(price,costs[i])
        return pareto(make(add(price, p), fixed, [node]) for p, node in child.items())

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
