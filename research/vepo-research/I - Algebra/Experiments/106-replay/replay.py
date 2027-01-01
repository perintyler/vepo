"""Worst-case inspection schedules for histories of singleton or pair edits."""

from collections import Counter, defaultdict, deque
from math import inf

from directed import Directed


class Replay:
    """All-pass simulation. See REPLAY.md for correcting actual observations.

    Call start exactly once before any step. Supply a declared edit to
    step and inspect the returned indices. Keep observed failures until
    reset, including the initial known failures. Their earliest rank
    is the true answer. No knowledge of future edits is needed online.
    """

    def __init__(self, ranks, footprints, status=None):
        self._game = Directed(ranks, footprints, status)
        self._paid = set()
        self.work = Counter()
        self._started = False

    def _constraints(self):
        g = self._game
        # Recover capacities from signed debt and exposure events.
        live = defaultdict(set)
        for i, v in enumerate(g._status):
            if v is None:
                live[g._incoming[i].top()].add(i)
        debt = 0
        active = set()
        for j in range(g._end):
            debt += g._difference.data[g._difference.base+j][0]
            active.update(live[j])
            yield active, len(active)-debt

    def _settle(self, future):
        g = self._game
        choices = []
        # Compute all decisions using one snapshot of the prefix constraints.
        for active, capacity in self._constraints():
            if future is None:
                while len(active-self._paid) > capacity:
                    group = sorted(active-self._paid)[:capacity+1]
                    self._paid.update(group)
                    self.work['groups'] += 1
                    self.work['marked'] += len(group)
                    self.work['largest'] = max(self.work['largest'], len(group))
            while len(active) - len(choices) > capacity:
                if future is None:
                    i = min((active & self._paid).difference(choices))
                else:
                    i = max(active.difference(choices),
                            key=lambda v: (future[v][0] if future[v] else inf, -v))
                choices.append(i)
        assert len(choices) == g.needed()
        self._paid.difference_update(choices)
        for i in choices:
            g._set(i, True)
        assert not g.needed()
        self.work['inspections'] += len(choices)
        return tuple(choices)

    def start(self):
        if self._started:
            raise ValueError('already started')
        self._started = True
        return self._settle(None)

    def _reset(self, items):
        g = self._game
        e = g._edge(items)
        if e and e not in g._edges:
            raise ValueError('undeclared reset')
        self._paid.difference_update(e)
        for i in e:
            g._set(i, None)
        assert g.needed() <= 2

    def step(self, items):
        if not self._started:
            raise ValueError('start first')
        self._reset(items)
        return self._settle(None)


def farthest(ranks, footprints, status, trace):
    """Optimal at one rank. A heuristic with multiple ranks.

    Return the initial plan followed by one tuple per announced edit.
    """
    replay = Replay(ranks, footprints, status)
    future = defaultdict(deque)
    edges = [replay._game._edge(items) for items in trace]
    for t, e in enumerate(edges):
        for i in e:
            future[i].append(t)
    result = [replay._settle(future)]
    for e in edges:
        replay._reset(e)
        for i in e:
            future[i].popleft()
        result.append(replay._settle(future))
    return result
