"""Verify final independent edit menus on acyclic path-count graphs."""

from collections import Counter


def _dot(a, b):
    return sum(v * b.get(i, 0) for i, v in a.items())


def _minus(a, b):
    c = dict(a)
    for i, v in b.items():
        c[i] = c.get(i, 0) - v
    return {i: v for i, v in c.items() if v}


def _valid(v):
    return type(v) is int and v > 0


def _check_vector(vector, n):
    if any(type(i) is not int or not 0 <= i < n or not _valid(x)
           for i, x in vector.items()):
        raise ValueError('expected in-range states and positive integer counts')


class _Index:
    def __init__(self, graph, start, work, max_pairs, max_steps):
        self.work = work
        self.out = [{} for _ in graph]
        self.back = [{} for _ in graph]
        self.n = n = len(graph)
        self.mass = dict(start)
        _check_vector(self.mass, n)
        if len(start) ** 2 > max_pairs:
            raise OverflowError('state-pair limit exceeded')
        for i, edges in enumerate(graph):
            for x, j, weight in edges:
                if type(j) is not int or not i < j < n or not _valid(weight):
                    raise ValueError('expected forward edges with positive integer weights')
                self.out[i].setdefault(x, []).append((j, weight))
                self.back[j].setdefault(x, []).append((i, weight))
                self.mass[j] = self.mass.get(j, 0) + self.mass.get(i, 0) * weight

        # G[i,j] counts pairs of equally labelled paths to states i and j.
        # Every step advances both components, so row order is topological.
        self.gram = [{} for _ in graph]
        size = len(start) ** 2
        for i, a in start.items():
            self.gram[i] = {j: a * b for j, b in start.items()}
        steps = 0
        for i, row in enumerate(self.gram):
            for j, value in row.items():
                for x, left in self.out[i].items():
                    right = self.out[j].get(x, ())
                    steps += 1 + len(left) * len(right)
                    if steps > max_steps:
                        raise OverflowError('synchronized work limit exceeded')
                    if not right:
                        continue
                    for k, a in left:
                        dst = self.gram[k]
                        for l, b in right:
                            if l not in dst:
                                size += 1
                                if size > max_pairs:
                                    raise OverflowError('state-pair limit exceeded')
                            dst[l] = dst.get(l, 0) + value * a * b
        work.update(pairs=size, steps=steps)

    def project(self, f):
        result = Counter()
        for i, weight in f.items():
            self.work['products'] += len(self.gram[i])
            for j, count in self.gram[i].items():
                result[j] += weight * count
        return result

    def pull(self, f, word):
        for token in reversed(word):
            result = Counter()
            for i, v in f.items():
                self.work['pull_rows'] += 1
                for j, weight in self.back[i].get(token, ()):
                    result[j] += weight * v
                    self.work['pull_edges'] += 1
            f = {i: v for i, v in result.items() if v}
            if not f:
                break
        return f

    def repeat(self, f, word, sign):
        # Solve g = f + sign M_word g by reverse topological substitution.
        offsets = {}
        for p, token in enumerate(word):
            offsets.setdefault(token, []).append(p)
        values = [{} for _ in word]
        for i in reversed(range(self.n)):
            values[0][i] = f.get(i, 0)
            for token, edges in self.out[i].items():
                self.work['row_labels'] += 1
                for p in offsets.get(token, ()):
                    nxt = values[(p + 1) % len(word)]
                    self.work['repeat_edges'] += len(edges)
                    v = sum(w * nxt.get(j, 0) for j, w in edges)
                    if p:
                        if v:
                            values[p][i] = v
                    else:
                        values[0][i] += sign * v
        return {i: v for i, v in values[0].items() if v}


class Residual:
    """Path counts left after zero or more certified right divisions."""

    def __init__(self, index, final):
        self._index = index
        self._final = final
        self._projection = None
        self.mass = _dot(final, index.mass)

    def count(self, word):
        """Return the multiplicity of one token sequence."""
        return _dot(self._index.pull(self._final, tuple(word)), self._index.start)

    def _optional(self, word):
        index = self._index
        f = self._final
        if self._projection is None:
            self._projection = index.project(f)
        h = self._projection
        g = index.repeat(f, word, -1)
        # Root-restricted sum of squares, after subtracting all words
        # ending in this block. No suffix-matching automaton is needed.
        if 2 * _dot(g, h) != _dot(f, h):
            return 'no', None
        all_tails = index.repeat(f, word, 1)
        far = index.pull(all_tails, word * 3)
        if _dot(far, h):
            return 'unknown', None
        return 'yes', Residual(index, _minus(f, g))

    def divide(self, menu):
        """Test whether this series ends with an independent one- or two-way choice.

        Returns ('yes', residual), ('no', None) or ('unknown', None).
        Only 'yes' authorizes stripping the stage under the count observer.
        """
        options = tuple(map(tuple, menu))
        if len(options) not in (1, 2) or len(set(options)) != len(options):
            raise ValueError('expected one or two distinct words')
        options = sorted(options, key=len)
        index = self._index
        u = options[0]
        a = index.pull(self._final, u)
        if len(options) == 1:
            if _dot(a, index.mass) != self.mass:
                return 'no', None
            return 'yes', Residual(index, a)
        v = options[1]
        if v[len(v) - len(u):] == u:
            if _dot(a, index.mass) != self.mass:
                return 'no', None
            base = Residual(index, a) if u else self
            return base._optional(v[:len(v) - len(u)])
        if 2 * _dot(a, index.mass) != self.mass:
            return 'no', None
        difference = _minus(a, index.pull(self._final, v))
        if _dot(difference, index.project(difference)):
            return 'no', None
        return 'yes', Residual(index, a)


def index_paths(graph, start, final, *, work=None, max_pairs=1_000_000, max_steps=5_000_000):
    """Index a nonzero finite multiset of outputs on an acyclic graph.

    graph[i] lists (token, destination, weight) edges with destination > i.
    start and final map state numbers to positive integer weights. Each edge
    emits exactly one hashable token. Repeated paths add multiplicities.
    The limits apply only to synchronized index construction.
    """
    if not _valid(max_pairs) or not _valid(max_steps):
        raise ValueError('expected positive integer index limits')
    if work is None:
        work = Counter()
    graph = tuple(graph)
    start, final = dict(start), dict(final)
    _check_vector(final, len(graph))
    index = _Index(graph, start, work, max_pairs, max_steps)
    index.start = start
    result = Residual(index, final)
    if not result.mass:
        raise ValueError('empty output family')
    return result
