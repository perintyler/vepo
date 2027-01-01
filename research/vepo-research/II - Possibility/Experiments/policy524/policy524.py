"""Construct and check shared exact byte decision trees on legal workload faces."""

from functools import cache
from operator import add

from adaptive519 import Front, setup519, groups, models
from spelling_cost import bits
from spelling_source import require


class Forest:
    """Terminals store whole keys. Each lookup carries its own read mask."""

    def __init__(self, work):
        self.work = work
        self.nodes = [None]
        self.unique = {}

    def intern(self, node):
        if node not in self.unique:
            self.work.charge("nodes", 1, 65534)
            self.unique[node] = len(self.nodes)
            self.nodes.append(node)
        return self.unique[node]

    def lookup(self, root, word):
        used = 0
        while root:
            node = self.nodes[root]
            if isinstance(node, bytes):
                for j, x in enumerate(word):
                    if not used >> j & 1:
                        used |= 1 << j
                        if node[j] != x:
                            return False, used.bit_count()
                return True, used.bit_count()
            j, edges = node
            used |= 1 << j
            root = dict(edges).get(word[j], 0)
        return False, used.bit_count()

    def check(self, t, keys, root, used=0):
        self.work.charge("expanded", 1, 2_000_000)
        node = self.nodes[root]
        if not keys:
            require(node is None)
        elif isinstance(node, bytes):
            require(t.index[node] == keys)
        else:
            pos, edges = node
            require(0 <= pos < t.n and not used >> pos & 1)
            parts = {x: keys & p for x, p in t.columns[pos].items() if keys & p}
            require(sorted(parts) == [x for x, _ in edges])
            self.work.charge("arcs", len(edges), 2_000_000)
            for x, nxt in edges:
                self.check(t, parts[x], nxt, used | 1 << pos)


def policies(model, keys, weights, cubes, forest, work):
    """Retain one backpointer per affine cost, prune on this domain only."""
    t = model.table
    variables = {b for row in weights.values() for b in row if b}
    f = Front(cubes, variables, work)
    values = {t.index[s]: tuple(row.get(i, 0) for i in f.cols)
              for s, row in weights.items()}
    sample = sum(b for b, row in values.items() if f.value(row))

    @cache
    def mass(r):
        work.charge("mass", len(f.cols) * r.bit_count())
        return tuple(map(sum, zip(*(values[b] for b in bits(r))))) if r else f.zero

    def prune(pool):
        return {row: pool[row] for row in f.prune(list(pool))}

    @cache
    def solve(k, r):
        work.charge("visits", 1, 400_000)
        pool = {}
        for j, children in model.choices((k, r)):
            current = {mass(r): ()}
            for q, sub in sorted(((q, solve(*q)) for q in children), key=lambda p: len(p[1])):
                count = len(current) * len(sub)
                work.charge("vectors", count, 2_000_000)
                work.charge("add", count * len(f.cols))
                require(count <= 100000)
                current = prune({tuple(map(add, a, b)): path + ((q, b),)
                                 for a, path in current.items() for b in sub})
            for row, path in current.items():
                pool.setdefault(row, (j, path))
        return prune(pool)

    def emit(k, r, row):
        if r:
            j, path = solve(k, r)[row]
            parts = dict(path)
        elif k.bit_count() == 1:
            return forest.intern(t.words[k.bit_length()-1])
        else:
            j = next(i for i, col in enumerate(t.columns)
                     if any(0 < (k & p) < k for p in col.values()))
            parts = {}
        edges = []
        for x, p in sorted(t.columns[j].items()):
            if k & p:
                child = k & p, r & p
                edges.append((x, emit(*child, parts.get(child))))
        return forest.intern((j, tuple(edges)))

    negative = sample & ~keys
    paid = tuple(t.n * a for a in mass(sample & keys))
    roots = {}
    if keys:
        for row in solve(keys, negative) if negative else [f.zero]:
            roots[tuple(map(add, row, paid))] = emit(keys, negative, row)
    else:
        roots[f.zero] = 0
    solve.cache_clear()
    mass.cache_clear()
    for row, root in roots.items():
        forest.check(t, keys, root)
        actual = [0] * len(row)
        for b in bits(sample | keys):
            word = t.words[b.bit_length()-1]
            yes, hops = forest.lookup(root, word)
            forest.work.charge("probes", hops)
            require(yes == bool(b & keys))
            if b & sample:
                forest.work.charge("weights", len(row))
                for i, x in enumerate(values[b]):
                    actual[i] += hops * x
        require(tuple(actual) == row)
    return f, roots


def dispatch(faces, work):
    """Negative leaves encode context numbers. Branches test physical flags."""
    nodes = []
    unique = {}

    def split(block):
        work.charge("blocks", 1, 400000)
        work.charge("faces", len(block))
        if len({c for c, _, _ in block}) == 1:
            return ~block[0][0]
        one = zero = 0
        for _, x, free in block:
            one |= x
            zero |= ~(x | free)
        scope = one & zero
        require(scope)
        work.charge("rank", scope.bit_count() * len(block))

        def rank(b):
            a = sum(bool(x & b) for _, x, _ in block)
            c = sum(not (x | m) & b for _, x, m in block)
            return a * c

        b = max(bits(scope), key=rank)
        low = split([r for r in block if not r[1] & b])
        high = split([r for r in block if (r[1] | r[2]) & b])
        if low == high:
            return low
        row = b.bit_length() - 1, low, high
        if row not in unique:
            unique[row] = len(nodes)
            nodes.append(row)
        return unique[row]

    def check(q, c, x, free):
        work.charge("checked", 1)
        if q < 0:
            require(c == ~q)
            return
        j, lo, hi = nodes[q]
        if not x >> j & 1:
            check(lo, c, x, free)
        if (x | free) >> j & 1:
            check(hi, c, x, free)

    roots = {}
    for n, block in faces.items():
        roots[n] = split(block)
        for r in block:
            check(roots[n], *r)
    return roots, nodes


def compile_all(data, w, u, a):
    pi, rows = setup519(*data)
    forest = Forest(a)
    contexts = []
    faces = {}
    total = shared = 0
    for m in models(*data[:3], w):
        t = m.table
        block = faces[t.n] = []
        for d, cubes in groups(t, m, pi, data[-1], w).items():
            f, choices = policies(m, d, rows[t.n], cubes, forest, u)
            F = list(choices)
            total += f.integrate(F)
            shared += min(map(f.value, F))
            block.extend((len(contexts), x, free) for x, free in cubes)
            contexts.append((t, d, f, choices))
        m.graph.clear()
    selectors = dispatch(faces, a)
    return forest, contexts, selectors, total, shared

