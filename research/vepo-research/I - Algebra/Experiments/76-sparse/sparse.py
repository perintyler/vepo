"""Sparse suffix cost index for binary edit plans and linked projections."""

from collections import Counter, defaultdict


def _better(a, b):
    return b if a is None or (b is not None and a[0] < b[0]) else a


def _insert(tree, lo, hi, pos, item, work):
    work['nodes'] += 1
    if hi - lo == 1:
        return (_better(tree[0], item) if tree else item), None, None
    mid = (lo + hi) // 2
    left, right = tree[1:] if tree else (None, None)
    if pos < mid:
        left = _insert(left, lo, mid, pos, item, work)
    else:
        right = _insert(right, mid, hi, pos, item, work)
    return _better(left and left[0], right and right[0]), left, right


def _suffix(tree, lo, hi, j, work):
    if tree is None or hi <= j:
        return None
    work['visits'] += 1
    if j <= lo:
        return tree[0]
    mid = (lo + hi) // 2
    return _better(_suffix(tree[1], lo, mid, j, work), _suffix(tree[2], mid, hi, j, work))


class SparsePair:
    """Exact two-row suffix costs in doubled units to include half-token premiums."""

    def __init__(self, a, b, *, header=1, extra=0, token_cost=None, discount=0,
                 projection=False, max_matches=100_000, work=None):
        if (type(header) is not int or header < 1 or type(extra) is not int or extra < 0
                or type(discount) is not int or not 0 <= discount <= header + extra
                or type(max_matches) is not int or max_matches < 1):
            raise ValueError('expected positive header and limit and nonnegative surcharge')
        self.work = work if work is not None else Counter()
        self.a, self.b = tuple(a), tuple(b)
        self.m, self.n = m, n = len(self.a), len(self.b)
        self.fixed = 0 if projection else 2 * header
        self.test = 2 * (header + extra - discount)
        weight = {}
        for t in self.a + self.b:
            if t not in weight:
                price = 1 if token_cost is None else token_cost(t)
                if type(price) is not int or price < 1:
                    raise ValueError('expected positive integer token cost')
                weight[t] = price

        def totals(w):
            v = [0] * (len(w) + 1)
            for i in reversed(range(len(w))):
                v[i] = v[i + 1] + (1 if projection else 2) * weight[w[i]]
            return v

        self.x, self.y = totals(self.a), totals(self.b)
        positions = defaultdict(list)
        for j, t in enumerate(self.b):
            positions[t].append(j)
        r = sum(len(positions[t]) for t in self.a)
        if r > max_matches:
            raise OverflowError('matching pair limit exceeded')
        self.work['matches'] += r
        self.points = [{} for _ in self.a] + [{}]
        self.roots = [None] * (m + 1)
        for i in reversed(range(m)):
            root = self.roots[i + 1]
            for j in positions[self.a[i]]:
                value, nxt = self._saving(i + 1, j + 1, 0)
                item = value + 2 * weight[self.a[i]], i, j, nxt
                self.points[i][j] = item
                root = _insert(root, 0, n, j, item, self.work)
            self.roots[i] = root

    def _saving(self, i, j, mode):
        if i == self.m and j == self.n:
            return 0, None
        charge = 0 if mode == 1 else self.test
        score, first = -charge, None
        exact = self.points[i].get(j)
        if exact:
            gain = exact[0] - (0 if mode == 0 else self.fixed)
            if gain > score:
                score, first = gain, exact
        top = _suffix(self.roots[i], 0, self.n, j, self.work)
        if top and top[0] - charge - self.fixed > score:
            score, first = top[0] - charge - self.fixed, top
        return score, first

    def twice(self, i=0, j=0, mode=2):
        """Twice optimum for suffixes i,j. Modes 0 fixed, 1 test, 2 fresh."""
        if not 0 <= i <= self.m or not 0 <= j <= self.n or mode not in (0, 1, 2):
            raise ValueError('invalid suffix or mode')
        return self.x[i] + self.y[j] - self._saving(i, j, mode)[0]

    def stages(self, name):
        """Reconstruct an optimal whole plan. The two arms use the supplied name."""
        _, link = self._saving(0, 0, 2)
        result = []
        i = j = 0
        while link:
            _, u, v, link = link
            if (i, j) != (u, v):
                result.append((name, self.a[i:u], self.b[j:v]))
            i, j = u + 1, v + 1
            while link and link[1] == i and link[2] == j:
                link = link[3]
                i += 1
                j += 1
            result.append((self.a[u:i],))
        if i != self.m or j != self.n:
            result.append((name, self.a[i:], self.b[j:]))
        return tuple(result)


def linked_bound(stages, header=1, *, extra=0, token_cost=None, discount=None,
                 enabled=(), max_matches=100_000, work=None):
    """Return a certified integer lower bound on any equivalent plan's cost.

    The assignment with exactly 'enabled' set to one and its complement
    determine two output rows. Each proved essential bit pays discount
    toward its mandatory menu. Default discount reserves the full test
    charge. Taking the maximum across queries remains a lower bound.
    """
    from once import _emit

    if work is None:
        work = Counter()
    plan = []
    counts = Counter()
    for stage in stages:
        g = tuple(stage)
        if len(g) == 1:
            plan.append((tuple(g[0]),))
        elif len(g) == 3:
            name, a, b = g[0], tuple(g[1]), tuple(g[2])
            if a != b:
                counts[name] += 1
            plan.append((name, a, b))
        else:
            raise ValueError('expected (word,) or (name, zero_word, one_word)')
    all_names = {g[0] for g in plan if len(g) == 3}
    on = set(enabled)
    if not on <= all_names:
        raise ValueError('unknown name')
    a, b = _emit(plan, on), _emit(plan, all_names - on)
    if discount is None:
        discount = header + extra
    pair = SparsePair(a, b, header=header, extra=extra, token_cost=token_cost,
                      discount=discount, max_matches=max_matches, work=work)
    essential = 0
    if discount:
        for name, n in counts.items():
            if n == 1:
                essential += 1
            else:
                work['single_tests'] += 1
                essential += _emit(plan, on ^ {name}) != a
    work['reserved'] += essential * discount
    return pair.twice() // 2 + essential * discount
