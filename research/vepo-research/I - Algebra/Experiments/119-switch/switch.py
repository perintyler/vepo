"""Output-sensitive visibility deltas under single-job undo and redo."""

from collections import Counter, defaultdict, deque
from dataclasses import dataclass


@dataclass(frozen=True)
class Routing:
    limit: int
    dense: frozenset
    outgoing: tuple


def orient(n, edges):
    """Minimize maximum outdegree. Edges are simple pairs 0 <= i < j < n."""
    owned = [set() for _ in range(n)]
    limit = 0
    witness = frozenset()
    for a, b in edges:
        if not 0 <= a < b < n or b in owned[a] or a in owned[b]:
            raise ValueError("invalid or repeated edge")
        parent = {a: None, b: None}
        queue = deque((a, b))
        while queue:
            i = queue.popleft()
            if len(owned[i]) < limit:
                while parent[i] is not None:
                    j = parent[i]
                    owned[j].remove(i)
                    owned[i].add(j)
                    i = j
                break
            for j in owned[i]:
                if j not in parent:
                    parent[j] = i
                    queue.append(j)
        else:
            witness = frozenset(parent)
            limit += 1
            i = a
        owned[i].add(b if i == a else a)
    return Routing(limit, witness, tuple(tuple(sorted(s)) for s in owned))


@dataclass
class _Arc:
    head: int
    tail_positive: bool
    ids: list
    slot: int = -1


class Switch:
    """Start at the full history. Flip returns unordered (atom ID, visible) pairs."""

    def __init__(self, history, *, work=None):
        n = history.jobs
        groups = defaultdict(list)
        self.work = work if work is not None else Counter()
        self._single = [[] for _ in range(n)]
        for i, (a, b) in enumerate(history.atoms):
            if a is None and b is None:
                continue
            if a is None or b is None:
                self._single[b if a is None else a].append((i, a is not None))
            else:
                groups[a, b].append(i)
        self.routing = orient(n, sorted(groups))
        self._active = [True] * n
        self._push = [[] for _ in range(n)]
        self._ready = [[] for _ in range(n)]
        self._size = [0] * n
        for a, targets in enumerate(self.routing.outgoing):
            for b in targets:
                arc = _Arc(b, a < b, groups[min(a, b), max(a, b)])
                self._push[a].append(arc)
                self._ready[b].append(None)
                if arc.tail_positive:
                    self._insert(arc)

    def _insert(self, arc):
        i = arc.head
        arc.slot = self._size[i]
        self._ready[i][arc.slot] = arc
        self._size[i] += 1

    def _remove(self, arc):
        i = arc.head
        self._size[i] -= 1
        row = self._ready[i]
        last = row[self._size[i]]
        row[arc.slot] = last
        last.slot = arc.slot
        row[self._size[i]] = None
        arc.slot = -1

    def flip(self, job):
        if type(job) is not int or not 0 <= job < len(self._active):
            raise ValueError("invalid job")
        active = self._active
        active[job] = on = not active[job]
        out = [(i, on == positive) for i, positive in self._single[job]]
        for k in range(self._size[job]):
            arc = self._ready[job][k]
            now = on != arc.tail_positive
            out.extend((i, now) for i in arc.ids)
        for arc in self._push[job]:
            now = on == arc.tail_positive
            if now:
                self._insert(arc)
            else:
                self._remove(arc)
            if active[arc.head] != arc.tail_positive:
                out.extend((i, now) for i in arc.ids)
        self.work.update(flips=1, push=len(self._push[job]),
                         ready=self._size[job], changed=len(out))
        return out
