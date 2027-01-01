"""Pairwise equality certification by packing known disagreements."""

from collections import Counter, OrderedDict, deque

from opaque import Colors


class Forest(Colors):
    """Optimal repair of a supplied forest. Forget unused negative facts."""

    def _solve(self):
        degrees = {i: len(row) for i, row in self._adj.items()}
        free = {i: len(v)+1 for i, v in self._blocks.items()}
        alive = set(degrees)
        leaves = deque(i for i, d in degrees.items() if d < 2)
        support = {i: set() for i in degrees}
        packed = 0
        while leaves:
            i = leaves.popleft()
            alive.remove(i)
            for j in self._adj[i]:
                if j not in alive:
                    continue
                count = min(free[i], free[j])
                if count:
                    packed += count
                    support[i].add(j)
                    support[j].add(i)
                    free[i] -= count
                    free[j] -= count
                degrees[j] -= 1
                if degrees[j] == 1:
                    leaves.append(j)
        if alive:
            raise ValueError('disequality graph must be a forest')
        self.work['visited'] += len(degrees)
        debt = len(degrees) - (self._goal-len(self.groups)) - packed
        if debt <= 0:
            return debt, set()
        self._adj = support
        seen = set()
        candidates = set()
        for i in support:
            if i in seen:
                continue
            seen.add(i)
            todo = [i]
            chosen = None
            while todo:
                j = todo.pop()
                if free[j] and chosen is None:
                    chosen = j
                for v in support[j]:
                    if v not in seen:
                        todo.append(v)
                        seen.add(v)
            if chosen is not None:
                candidates.add(chosen)
        return debt, candidates


class _Block:
    def __init__(self, i):
        self.slots = OrderedDict([(i, None)])
        self.links = OrderedDict()

    def spare(self):
        return len(self.slots) + 1 - len(self.links)

    def first(self):
        return next(iter(self.slots))


class Packing:
    """Online from a blank slate. Stores only a sufficient certificate."""

    def __init__(self, groups):
        self.groups = tuple(groups)
        if any(type(g) is not int for g in self.groups):
            raise ValueError('integer groups required')
        self.work = Counter()
        self._blocks = [_Block(i) for i in range(len(self.groups))]
        self._free = {g: OrderedDict() for g in self.groups}
        self._ready = OrderedDict()
        self._count = len(self.groups)
        self._edges = 0
        for i, x in enumerate(self._blocks):
            self._track(self.groups[i], x)

    def _track(self, group, x):
        row = self._free[group]
        if x.slots and x.spare():
            row[x] = None
        else:
            row.pop(x, None)
        if len(row) >= 2:
            self._ready[group] = None
        else:
            self._ready.pop(group, None)

    def needed(self):
        """Debt of this certificate, possibly above the true minimum."""
        return max(0, self._count-len(self._free)-self._edges)

    def _merge(self, x, y):
        if len(x.slots) < len(y.slots):
            x, y = y, x
        for i in y.slots:
            self._blocks[i] = x
            x.slots[i] = None
        for handle, other in y.links.items():
            assert other is not x
            other.links[handle] = x
            x.links[handle] = other
        self.work['moves'] += len(y.slots)+len(y.links)
        y.slots.clear()
        y.links.clear()
        self._count -= 1

    def _link(self, x, y):
        count = min(x.spare(), y.spare())
        for _ in range(count):
            handle = object()
            x.links[handle] = y
            y.links[handle] = x
        self._edges += count
        self.work['links'] += count

    def repair(self, compare):
        while self.needed():
            group = next(iter(self._ready))
            row = iter(self._free[group])
            x, y = next(row), next(row)
            equal = compare(x.first(), y.first())
            if type(equal) is not bool:
                raise ValueError('expected boolean')
            self.work['queries'] += 1
            if equal:
                self._merge(x, y)
            else:
                self._link(x, y)
            self._track(group, x)
            self._track(group, y)
        return self._edges == 0

    def step(self, i, compare):
        if self.needed():
            raise ValueError('repair first')
        if type(i) is not int or not 0 <= i < len(self.groups):
            raise IndexError('bad slot')
        group = self.groups[i]
        x = self._blocks[i]
        del x.slots[i]
        bound = len(x.slots)+1 if x.slots else 0
        while len(x.links) > bound:
            handle, other = x.links.popitem()
            del other.links[handle]
            self._edges -= 1
            self._track(group, other)
        self._track(group, x)
        if x.slots:
            self._count += 1
        self._blocks[i] = y = _Block(i)
        self._track(group, y)
        assert self.needed() <= 2
        return self.repair(compare)
