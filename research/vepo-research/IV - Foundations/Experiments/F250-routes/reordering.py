"""Safe adjacent swaps under checkpoint-dependent prefix checks. See REORDERING.md."""

from dataclasses import dataclass
from functools import cache


@dataclass(frozen=True)
class Route:
    connected: bool
    swaps: tuple[int, ...]


def _labels(xs):
    if (type(xs) is not tuple or any(type(x) is not str or not x for x in xs)
            or len(set(xs)) != len(xs)):
        raise ValueError("expected a tuple of distinct nonempty action names")


def _gaps(order, checkpoints):
    result = {}
    gap = 0
    for x in order:
        if x in checkpoints:
            gap += 1
        else:
            result[x] = gap
    return result


def _finish(order, target):
    """Insertion sort in the final gaps. Every swap removes one inversion."""
    current = list(order)
    steps = []
    for i, x in enumerate(target):
        j = current.index(x)
        while j > i:
            steps.append(j - 1)
            current[j - 1], current[j] = current[j], current[j - 1]
            j -= 1
    return tuple(steps)


class Schedule:
    def __init__(self, actions, checkpoints=(), forbidden=()):
        _labels(actions)
        _labels(checkpoints)
        if not 1 <= len(actions) <= 48 or not set(checkpoints) <= set(actions):
            raise ValueError("require 1..48 actions including all checkpoints")
        if type(forbidden) is not tuple or len(forbidden) > 512:
            raise ValueError("expected a tuple of at most 512 prohibitions")
        self._bits = {x: 1 << i for i, x in enumerate(actions)}
        self._chain = checkpoints
        self._fixed = frozenset(checkpoints)
        self._rules = []
        for rule in forbidden:
            if type(rule) is not tuple or len(rule) != 2:
                raise ValueError("expected (present, absent)")
            yes, no = rule
            _labels(yes)
            _labels(no)
            both = set(yes) | set(no)
            if (not both <= self._bits.keys() or set(yes) & set(no)
                    or len(both - self._fixed) > 2):
                raise ValueError("invalid pattern or more than two free actions")
            self._rules.append((sum(self._bits[x] for x in both),
                                sum(self._bits[x] for x in yes)))

    def _legal(self, mask):
        return all(mask & scope != value for scope, value in self._rules)

    def _validate(self, order):
        _labels(order)
        if set(order) != self._bits.keys() or tuple(x for x in order if x in self._fixed) != self._chain:
            raise ValueError("expected a permutation preserving checkpoint order")
        mask = 0
        if not self._legal(mask):
            raise ValueError("forbidden initial state")
        for x in order:
            mask |= self._bits[x]
            if not self._legal(mask):
                raise ValueError("schedule violates a prefix check")

    def _options(self, order, current, goal):
        """Move a single action one gap toward its destination."""
        for x, gap in current.items():
            if gap == goal[x]:
                continue
            direction = 1 if gap < goal[x] else -1
            w = list(order)
            j = w.index(x)
            steps = []
            while True:
                k = j + direction
                left = min(j, k)
                y = w[k]
                w[j], w[k] = y, x
                # Exactly one prefix changes under an adjacent transposition.
                if not self._legal(sum(self._bits[a] for a in w[:left + 1])):
                    break
                steps.append(left)
                if y in self._fixed:
                    yield tuple(steps), tuple(w)
                    break
                j = k

    def plan(self, start, target, *, shortest=False):
        self._validate(start)
        self._validate(target)
        if type(shortest) is not bool:
            raise ValueError("shortest must be Boolean")
        goal = _gaps(target, self._fixed)
        rank = {x: i for i, x in enumerate(target)}
        w = start
        steps = []
        detour = False
        while (current := _gaps(w, self._fixed)) != goal:
            fallback = None
            for option in self._options(w, current, goal):
                if fallback is None:
                    fallback = option
                moves, _ = option
                left, right = min(moves), max(moves) + 1
                if moves[0] == left:
                    direct = all(rank[w[left]] > rank[x] for x in w[left + 1:right + 1])
                else:
                    direct = all(rank[w[right]] < rank[x] for x in w[left:right])
                if direct:
                    break
            else:
                if fallback is None:
                    return Route(False, tuple(steps))
                detour = True
                option = fallback
            moves, w = option
            steps.extend(moves)
        if shortest and detour:
            return self._minimum(start, target, goal)
        return Route(True, tuple(steps) + _finish(w, target))

    def _minimum(self, start, target, goal):
        if len(start) > 12:
            raise ValueError("exact detour search limited to 12 actions")
        remaining = 20_000

        @cache
        def solve(order):
            nonlocal remaining
            if not remaining:
                raise ValueError("exact detour search exceeded 20000 states")
            remaining -= 1
            current = _gaps(order, self._fixed)
            if current == goal:
                return _finish(order, target)
            best = None
            for steps, nxt in self._options(order, current, goal):
                suffix = solve(nxt)
                if suffix is not None and (best is None or len(steps) + len(suffix) < len(best)):
                    best = steps + suffix
            return best

        try:
            answer = solve(start)
        finally:
            solve.cache_clear()
        if answer is None:
            raise AssertionError('lost a known feasible path')
        return Route(True, answer)

    def verify(self, start, target, route):
        """Check every swap and the endpoint or obstruction. Does not test optimality."""
        self._validate(start)
        self._validate(target)
        if (type(route) is not Route or type(route.connected) is not bool
                or type(route.swaps) is not tuple):
            raise ValueError("invalid route")
        w = list(start)
        for i in route.swaps:
            if type(i) is not int or not 0 <= i < len(w) - 1:
                raise ValueError("invalid swap index")
            w[i], w[i + 1] = w[i + 1], w[i]
            self._validate(tuple(w))
        if route.connected:
            return tuple(w) == target
        current = _gaps(w, self._fixed)
        goal = _gaps(target, self._fixed)
        return current != goal and not any(self._options(tuple(w), current, goal))
