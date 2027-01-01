"""Expected byte-probe costs when both providers and query counts change."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache

from spelling_cost import bits
from spelling_files import FileDictionary, class_keys, contributions, providers
from spelling_source import recover_by_path, require


def recover():
    """Map each query to a constant at 0 and signed coefficients at single bits."""
    dictionaries, (before, after) = recover_by_path()
    paths, pairs, stable = contributions(dictionaries)
    flags = {p: 1 << i for i, p in enumerate(paths)}
    values = defaultdict(Counter)
    for p in sorted(before.keys() | after.keys()):
        a, b = before.get(p, Counter()), after.get(p, Counter())
        for key in sorted(a.keys() | b.keys()):
            values[key][0] += a[key]
            if a[key] != b[key]:
                values[key][flags[p]] = b[key] - a[key]
    require(len(paths) == 151)
    require(sum(z[0] for z in values.values()) == 65205)
    require(sum(z.total() for z in values.values()) == 90541)
    return paths, pairs, stable, values


def models(pairs, stable, values, work):
    fixed, clauses = providers(pairs, stable)
    words = fixed | clauses.keys()
    for n in sorted(set(map(len, words))):
        lo = {k for k in fixed if len(k) == n}
        hi = {k for k in words if len(k) == n}
        profile = {k: 1 for k in values if len(k) == n}
        table = FileDictionary(n, lo, hi, profile, work)
        logic = {table.index[k]: pair for k, pair in clauses.items() if len(k) == n}
        yield Model(table, logic, {table.index[k]: values[k] for k in profile}, work)


def absent_mass(row, old, new):
    """Expected count restricted to failure of an OR of provider literals."""
    if old & new:
        return Fraction(0)
    scope = old | new
    twice = sum(a * (2 if not i or i & old else 0 if i & new else 1)
                for i, a in row.items())
    return Fraction(twice, 2 << scope.bit_count())


class Model:
    def __init__(self, table, logic, weights, work):
        self.table = table
        self.logic = logic
        self.weights = weights
        require(sum(logic) == table.optional and sum(weights) == table.sample)
        self.details = [list(class_keys(table, logic, col, work)) for col in table.columns]
        self.graph = {}
        self.work = work

    def mandatory(self):
        """First probe for nonempty dictionaries and unread bytes on positives."""
        t = self.table
        old = new = 0
        for a, b in self.logic.values():
            old |= a
            new |= b
        cost = Fraction(0)
        for key, row in self.weights.items():
            mean = absent_mass(row, 0, 0)
            cost += mean
            if not t.fixed:
                cost -= absent_mass(row, old, new)
            if key & t.fixed:
                cost += (t.n - 1) * mean
            elif key & t.optional:
                cost += (t.n - 1) * (mean - absent_mass(row, *self.logic[key]))
        return cost

    def choices(self, state):
        """Actions for nonempty compatible keys and sampled negatives."""
        if state in self.graph:
            return self.graph[state]
        keys, rows = state
        require(keys and rows and not keys & rows)
        self.work.charge("states", 1, 400_000)
        options = {}
        for j, col in enumerate(self.table.columns):
            self.work.charge("class_scan", len(col))
            children = tuple((keys & p, rows & p) for p in col.values() if keys & p and rows & p)
            if not children:
                options = {(): j}
                break
            if children != (state,):
                options.setdefault(children, j)
        require(options)
        self.work.charge("options", len(options), 2_000_000)
        self.work.charge("arcs", sum(map(len, options)), 2_000_000)
        self.graph[state] = [(j, ch) for ch, j in options.items()]
        return self.graph[state]

    def observations(self, j):
        """A class observation includes the byte and its compatible keyset."""
        t = self.table
        for byte, scope, _, keys in self.details[j]:
            groups = defaultdict(list)
            for x, d in keys.items():
                groups[d].append(x)
            for d, xs in groups.items():
                rows = t.columns[j][byte] & t.sample & ~d
                if d and rows:
                    yield byte, scope, xs, (d, rows)


class Lanes:
    """Lane 0 is unconditional. Each flag gets two further lanes, off then on."""

    def __init__(self, count, width=42):
        require(0 <= count <= 256 and 2 <= width <= 128)
        self.count = count
        self.width = width
        self.limit = (1 << (width - 1)) - 1
        self.ones = sum(1 << (i * width) for i in range(2 * count + 1))
        self.guard = self.ones << (width - 1)
        # Adding this unit shifts the paired lanes by -1 and +1.
        self.unit = {1 << i: ((1 << width) - 1) << ((2*i + 1) * width)
                     for i in range(count)}

    def minimum(self, a, b):
        flags = ((a | self.guard) - b) & self.guard
        select = flags - (flags >> (self.width - 1))
        return a ^ ((a ^ b) & select)

    def unpack(self, value):
        require(value >= 0 and value.bit_length() <= self.width * (2*self.count + 1))
        require(not value & self.guard)
        return [(value >> (i*self.width)) & self.limit for i in range(2*self.count + 1)]


def root_costs(model, lanes, depth, work):
    """Return expected negative continuation costs in units of 1 / (2 << depth)."""
    t = model.table
    require(0 <= depth <= 20)
    bound = 0
    for row in model.weights.values():
        require(all((i == 0 or i in lanes.unit) and type(a) is int for i, a in row.items()))
        require(row.get(0, 0) + sum(min(0, a) for i, a in row.items() if i) >= 0)
        bound += sum(max(0, a) for a in row.values())
    require(bound * t.n * (2 << depth) <= lanes.limit)

    @cache
    def basis(rows):
        z = Counter()
        work.charge("mass", rows.bit_count())
        for key in bits(rows):
            work.charge("terms", len(model.weights[key]))
            z.update(model.weights[key])
        mean = z[0] + z.total()
        slopes = sum(lanes.unit[b] * a for b, a in z.items() if b and a)
        return z, mean, slopes

    def solve(state, members, xs):
        @cache
        def mass(rows):
            z, mean, slopes = basis(rows)
            work.charge("local", len(members) * (2*len(xs) + 1))
            coeff = [z[b] for b in members]
            weights = [mean + sum(a if b & x else -a for b, a in zip(members, coeff))
                       for x in xs]
            result = sum(weights) * lanes.ones + len(xs) * slopes
            # Inside flags condition the entire local class. Replace their
            # outside-flag slopes by correlations with actual assignment mass.
            for b, a in zip(members, coeff):
                corr = sum(y if b & x else -y for x, y in zip(xs, weights))
                result += lanes.unit[b] * (corr - len(xs)*a)
            return result

        @cache
        def visit(q):
            best = None
            options = model.choices(q)
            work.charge("decisions", len(options))
            for _, children in options:
                work.charge("edges", len(children))
                cost = sum(visit(child) for child in children)
                best = cost if best is None else lanes.minimum(best, cost)
            return mass(q[1]) + best

        result = visit(state)
        visit.cache_clear()
        mass.cache_clear()
        return result

    rows = []
    for j in range(t.n):
        total = 0
        for _, scope, xs, state in model.observations(j):
            work.charge("groups", 1)
            shift = depth - scope.bit_count()
            require(shift >= 0)
            total += solve(state, tuple(bits(scope)), xs) << shift
        rows.append(lanes.unpack(total))
    basis.cache_clear()
    return rows


def analyze(pairs, stable, values, work, depth=12):
    lanes = Lanes(len(pairs))
    base = Fraction(0)
    gains, roots = {}, {}
    for model in models(pairs, stable, values, work):
        rows = root_costs(model, lanes, depth, work)
        columns = list(zip(*rows))
        best = list(map(min, columns))
        base += model.mandatory() + Fraction(best[0], 2 << depth)
        n = model.table.n
        roots[n] = [col.index(v) for col, v in zip(columns, best)]
        gains[n] = [2*best[0] - a - b for a, b in zip(best[1::2], best[2::2])]
        require(all(v >= 0 for v in gains[n]))
    return base, gains, roots
