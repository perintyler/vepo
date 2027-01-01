"""Construct and check shared exact byte decision trees on legal workload faces."""

from collections import Counter
from functools import cache
from operator import add

from joint_profile import models
from legal_faces import groups, setup
from spelling_cost import bits
from spelling_source import require


def maximum(terms, on, free):
    return sum(a for i, a in terms if not i or on & i or (a > 0 and free & i))


class Front:
    """A vector holds a constant followed by signed coefficients on file bits."""

    def __init__(self, cubes, variables, work):
        self.work = work
        self.cubes = cubes
        self.cols = (0, *sorted(variables))
        self.zero = (0,) * len(self.cols)
        mass = Counter()
        for x, m in cubes:
            require(not x & m)
            count = 1 << m.bit_count()
            mass[0] += count
            work.charge("bits", x.bit_count() + m.bit_count())
            for b in bits(x):
                mass[b] += count
            for b in bits(m):
                mass[b] += count // 2
        self.means = tuple(mass[b] for b in self.cols)

    def value(self, row):
        return sum(x*y for x, y in zip(row, self.means))

    def beats(self, a, b):
        terms = [(i, x-y) for i, x, y in zip(self.cols, a, b) if x != y]
        self.work.charge("compare", len(self.cols))
        for on, free in self.cubes:
            self.work.charge("tests", len(terms))
            if maximum(terms, on, free) > 0:
                return False
        return True

    def prune(self, pool):
        if len(pool) <= 1:
            return pool
        out = []
        for row in sorted(set(pool), key=lambda z: (self.value(z), z)):
            if not any(self.beats(other, row) for other in out):
                out.append(row)
        self.work["peak"] = max(self.work["peak"], len(out))
        require(len(out) <= 2048)
        return out

    def integrate(self, rows):
        """Split a face only if some action can beat the best fixed one."""
        if len(rows) == 1:
            return self.value(rows[0])

        def visit(on, free, pool):
            self.work.charge("integration", 1, 2_000_000)

            def twice(row):
                return sum(y * (2 if not i or i & on else 1 if i & free else 0)
                           for i, y in zip(self.cols, row))

            best = min(pool, key=twice)
            left = [best]
            rank = Counter()
            for row in pool:
                if row == best:
                    continue
                terms = [(i, x-y) for i, x, y in zip(self.cols, best, row) if x != y]
                self.work.charge("decide", len(terms))
                if maximum(terms, on, free) > 0:
                    left.append(row)
                    for i, a in terms:
                        if i & free:
                            rank[i] += abs(a)
            if len(left) == 1:
                return (twice(best) << free.bit_count()) // 2
            b = max(rank, key=rank.get)
            return visit(on, free ^ b, left) + visit(on | b, free ^ b, left)

        return sum(visit(x, m, rows) for x, m in self.cubes)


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
    pi, rows = setup(data[2], data[3])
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

