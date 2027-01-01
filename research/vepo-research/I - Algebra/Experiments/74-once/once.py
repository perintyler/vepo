"""Compile a linked word plan to an optimal read-once named interface."""

from collections import Counter, deque
from dataclasses import dataclass
from itertools import combinations

from branch_map import branch_map
from frame import frame_binary
from linked import linked_difference


@dataclass(frozen=True)
class Compilation:
    """Either a certified named plan or a diagnostic with relevant names."""

    plan: tuple | None
    reason: str
    names: tuple


def _emit(plan, enabled):
    result = []
    for stage in plan:
        if len(stage) == 1:
            result.extend(stage[0])
        else:
            result.extend(stage[2 if stage[0] in enabled else 1])
    return tuple(result)


def _window(base, word):
    front = back = 0
    while front < len(base) and base[front] == word[front]:
        front += 1
    while back < len(base) and base[-1 - back] == word[-1 - back]:
        back += 1
    return front, len(base) - back, len(word) - len(base)


def _schedule(base, single, windows, order):
    result = []
    cursor = 0
    for name in order:
        last, first_end, change = windows[name]
        if cursor > last:
            return None
        end = max(first_end, cursor)
        result.append((name, base[cursor:end], single[name][cursor:end + change]))
        cursor = end
    if cursor < len(base):
        result.append((base[cursor:],))
    return tuple(result)


def _basis(base, single, both, work):
    active = [i for i, w in single.items() if w != base]
    windows = {i: _window(base, single[i]) for i in active}
    after = {i: [] for i in active}
    incoming = Counter()
    for i, j in combinations(active, 2):
        work['pair_tests'] += 1
        expected = both(i, j)
        good = []
        for order in ((i, j), (j, i)):
            pair = _schedule(base, single, windows, order)
            if pair is not None and _emit(pair, order) == expected:
                good.append(order)
        if not good:
            return Compilation(None, 'pair', (i, j))
        if len(good) == 1:
            u, v = good[0]
            after[u].append(v)
            incoming[v] += 1
    queue = deque(i for i in active if not incoming[i])
    order = []
    while queue:
        i = queue.popleft()
        order.append(i)
        for j in after[i]:
            incoming[j] -= 1
            if not incoming[j]:
                queue.append(j)
    if len(order) != len(active):
        return Compilation(None, 'cycle', tuple(i for i in active if incoming[i]))
    plan = _schedule(base, single, windows, order)
    assert plan is not None
    return Compilation(plan, 'candidate', ())


def _orient(plan, flips):
    return tuple((g[0], g[2], g[1]) if len(g) == 3 and g[0] in flips else g for g in plan)


def _frame(plan, header, token_cost):
    menus = [g if len(g) == 1 else g[1:] for g in plan]
    names = [g[0] for g in plan if len(g) == 3]
    target = frame_binary(menus, header, token_cost=token_cost)
    mapping = branch_map(menus).transport(branch_map(target))
    slots = [None] * len(names)
    for name, (i, flip) in zip(names, mapping):
        slots[i] = name, flip
    links = iter(slots)
    result = []
    for g in target:
        if len(g) == 1:
            result.append(g)
        else:
            name, flip = next(links)
            result.append((name, g[flip], g[1 - flip]))
    return tuple(result)


def compile_once(stages, header=1, *, token_cost=None, work=None):
    """Compile linked.py stages to an exact plan using each name at most once.

    Minimize stored token costs plus a positive integer header per stage.
    token_cost(token) is a positive integer, defaulting to one. Returns a
    Compilation with plan=None if the named behavior cannot be realized.
    """
    if type(header) is not int or header < 1:
        raise ValueError('expected positive menu overhead')
    if work is None:
        work = Counter()
    plan = []
    changes = Counter()
    for stage in stages:
        g = tuple(stage)
        if len(g) == 1:
            plan.append((tuple(g[0]),))
        elif len(g) == 3:
            i, x, y = g[0], tuple(g[1]), tuple(g[2])
            plan.append((i, x, y))
            changes[i] += len(y) - len(x)
        else:
            raise ValueError('expected (word,) or (name, zero_word, one_word)')
    flips = {i for i, v in changes.items() if v < 0}
    oriented = _orient(plan, flips)
    base = _emit(oriented, ())
    single = {i: _emit(oriented, (i,)) for i in changes}
    candidate = _basis(base, single, lambda i, j: _emit(oriented, (i, j)), work)
    if candidate.plan is None:
        return candidate
    result = _orient(_frame(candidate.plan, header, token_cost), flips)
    witness = linked_difference(plan, result, work=work)
    if witness is not None:
        return Compilation(None, 'interaction', tuple(i for i, v in witness.items() if v))
    return Compilation(result, 'ok', ())
