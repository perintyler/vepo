"""Feasible greedy and best insertion search for grouped file imports."""

from itertools import accumulate
from operator import or_

from migration_check import require
from migration_order import Budget, Scheduler


def greedy(s, constraints, reverse):
    x = 0
    order = []
    while x != s.universe:
        scores = s.delta(x, reverse)
        j = min((b for b in scores if not constraints[b] & ~x),
                key=lambda b: (scores[b], b))
        order.append(j)
        x |= j
    return order[::-1] if reverse else order


def profile(s, order):
    return [s.cost(x) for x in accumulate(order, or_, initial=0)]


def objective(values):
    return max(values), sum(values)


def improve(groups, s, order, values, work):
    """Price each insertion by accumulating the changes at crossed ranks."""
    path = list(accumulate(order, or_, initial=0))
    add = [s.delta(x, False) for x in path]
    drop = [s.delta(s.universe ^ x, True) for x in path]
    left = list(accumulate(values, max))
    right = list(accumulate(values[::-1], max))[::-1]
    best = objective(values)
    choice = None
    for i, b in enumerate(order):
        for forward in (True, False):
            high = 0
            total = sum(values)
            positions = range(i+1, len(order)) if forward else range(i-1, -1, -1)
            for j in positions:
                work.charge("moves", 1, 2_000_000)
                if forward:
                    if groups.succ[b] & order[j]:
                        break
                    v = values[j+1]+drop[j+1][b]
                    total += v-values[j]
                else:
                    if groups.pred[b] & order[j]:
                        break
                    v = values[j]+add[j][b]
                    total += v-values[j+1]
                high = max(high, v)
                candidate = max(high, left[min(i, j)], right[max(i, j)+1]), total
                if candidate < best:
                    best, choice = candidate, (i, j)
    if choice is None:
        return None
    i, j = choice
    result = order.copy()
    result.insert(j, result.pop(i))
    curve = profile(s, result)
    require(objective(curve) == best)
    return result, curve


def insertion(groups, a, b, work):
    budget = Budget()
    s = Scheduler(groups.ids, a, b, budget)
    initial = [greedy(s, groups.pred, False), greedy(s, groups.succ, True)]
    order, curve = min(((q, profile(s, q)) for q in initial), key=lambda p: objective(p[1]))
    for _ in range(80):
        if work["moves"]+len(order)**2 > 2_000_000:
            break
        move = improve(groups, s, order, curve, work)
        if move is None:
            break
        order, curve = move
    work["insertion"] = budget["work"]
    ids = [b.bit_length()-1 for b in order]
    require(groups.repair(ids) == ids)
    return ids, curve
