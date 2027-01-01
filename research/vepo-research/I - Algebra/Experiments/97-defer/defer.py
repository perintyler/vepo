"""Budgeted online equality testing for SURGERY.md path indices."""

from collections import Counter


def _combine(left, right):
    # Incoming parity of known failures affects which failures add credit.
    a, u, v, m, n, dirty, first = left
    b, x, y, h, k, unknown, other = right
    if a:
        x, y, h, k = y, x, k, h
    return (a ^ b, u + x, v + y, max(m, u + h), max(n, v + k),
            min(dirty, unknown), min(first, other))


class Deferred:
    """Compile initial status and update after substitutions.

    Integer budget >=2 caps comparisons per replaced position. None means
    fully lazy with an amortized bound only. Use a genuine SURGERY.md index.
    """

    def __init__(self, index, data, *, budget=3, work=None):
        if budget is not None and (type(budget) is not int or budget < 2):
            raise ValueError('invalid comparison budget')
        self._budget = budget
        self._data = list(data)
        if len(self._data) != index.slots:
            raise ValueError('wrong payload size')
        self.index = index
        self.work = work if work is not None else Counter()
        self._incident = [[] for _ in self._data]
        self._end = len(index.edges)
        self._base = 1 << (max(1, self._end) - 1).bit_length()
        self._pass = (0, 0, 0, 0, 0, self._end, self._end)
        self._tree = [self._pass] * (2 * self._base)
        for j, (x, y, _) in enumerate(index.edges):
            self._incident[x].append(j)
            self._incident[y].append(j)
            self._tree[self._base + j] = (0, 1, 1, 1, 1, j, j)
        for i in range(self._base - 1, 0, -1):
            self._tree[i] = _combine(self._tree[2*i], self._tree[2*i + 1])
        self._pending = self._end
        self._settle()

    @property
    def pending(self):
        return self._pending

    def _update(self, edge, value):
        i = self._base + edge
        while self._tree[i] != value:
            self._tree[i] = value
            if i == 1:
                break
            i //= 2
            self.work['nodes'] += 1
            value = _combine(self._tree[2*i], self._tree[2*i + 1])

    def _settle(self):
        count = 0
        while True:
            _, _, _, peak, _, j, first = self._tree[1]
            if self._budget is None:
                if j != first or j == self._end:
                    return count
            elif peak <= 0:
                return count
            x, y, _ = self.index.edges[j]
            count += 1
            self.work['comparisons'] += 1
            self._pending -= 1
            if self._data[x] == self._data[y]:
                self._update(j, self._pass)
            else:
                credit = (self._budget or 2) - 2
                self._update(j, (1, -credit, 0, 0, 0, self._end, j))

    def earliest(self):
        j = self._tree[1][-1]
        if j < self._end:
            return self.index.probes[self.index.edges[j][2]]
        rank = self.index.length_failure
        return self.index.probes[rank] if rank is not None else None

    def replace(self, position, value):
        return self.batch([(position, value)])

    def batch(self, edits):
        edits = tuple(edits)
        if any(type(i) is not int or not 0 <= i < len(self._data) for i, _ in edits):
            raise IndexError('invalid position')
        changed = dict(edits)
        for i, value in changed.items():
            self._data[i] = value
            for j in self._incident[i]:
                if self._tree[self._base + j][-2] == self._end:
                    self._pending += 1
                    self._update(j, (0, 1, 1, 1, 1, j, j))
        count = self._settle()
        assert self._budget is None or count <= self._budget * len(changed)
        self.work['peak'] = max(count, self.work['peak'])
        return self.earliest()
