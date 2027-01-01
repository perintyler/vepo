"""Recover correlated word membership and exact byte-class costs from whole files."""

from collections import Counter
from functools import reduce
from operator import or_

from spelling_cost import Dictionary, bits, subsets
from spelling_cover import minimum_entries
from spelling_roots import polynomial
from spelling_source import recover_files, require


def contributions(dictionaries):
    """A missing projected path contributes no words."""
    (old, before), (new, after) = dictionaries
    paths = sorted(old.keys() | new.keys())
    require(not any(q.startswith(p + "/") for p in paths for q in paths))
    flags, pairs, stable = [], [], set()
    for p in paths:
        if old.get(p) == new.get(p):
            require(before[p] == after[p])
            stable.update(before[p])
        else:
            flags.append(p)
            pairs.append((before.get(p, set()), after.get(p, set())))
    return flags, pairs, stable


def providers(pairs, stable):
    old, new = Counter(), Counter()
    for i, (before, after) in enumerate(pairs):
        for key in before:
            old[key] |= 1 << i
        for key in after:
            new[key] |= 1 << i
    fixed = stable | {k for k in old if old[k] & new[k]}
    variable = (old.keys() | new.keys()) - fixed
    return fixed, {k: (old[k], new[k]) for k in sorted(variable)}


def assemble(pairs, stable, mask):
    return stable.union(*(pair[mask >> i & 1] for i, pair in enumerate(pairs)))


class FileDictionary(Dictionary):
    """Generate continuations lazily for reachable classes only."""

    def compile_root(self, column):
        return []

    def direct(self, keys):
        """All first-position scores minus the common first probe."""
        base = (self.n - 1) * self.weight(keys)
        return [base + sum(self.negative_cost(keys & p, self.sample & p & ~keys)
                           for p in col.values()) for col in self.columns]


def class_keys(t, logic, col, work):
    """Enumerate projected file assignments only within one byte class."""
    for byte, part in sorted(col.items()):
        base, variable = part & t.fixed, part & t.optional
        if not (base or variable):
            continue
        tests = [(k, *logic[k]) for k in bits(variable)]
        scope = reduce(or_, (a | b for k, a, b in tests), 0)
        work.charge("entries", 1 << scope.bit_count(), 2_000_000)
        work.charge("membership", len(tests) << scope.bit_count())
        keys = {x: base | sum(k for k, a, b in tests if a & ~x or b & x)
                for x in subsets(scope)}
        yield byte, scope, variable, keys


class FileCosts:
    """The cover solver sees file masks. Continuations still use word masks."""

    def __init__(self, table, clauses, work):
        t = table
        self.n = t.n
        self.logic = {t.index[k]: pair for k, pair in clauses.items() if len(k) == t.n}
        require(sum(self.logic) == t.optional)
        self.optional = reduce(or_, (a | b for a, b in self.logic.values()), 0)
        self.old, self.new = 0, self.optional
        # Include all file masks in separation. On empty masks every position
        # ties. Actual lookup and reported cost are then handled by a guard.
        self.fixed = 1 << self.optional.bit_length()
        self.roots, self.details, self.prices = [], [], []
        for col in t.columns:
            root, groups, price = [], [], 0
            for byte, scope, variable, keys in class_keys(t, self.logic, col, work):
                sample = col[byte] & t.sample
                costs = {x: ((self.n - 1) * t.weight(d) + t.negative_cost(d, sample & ~d))
                         for x, d in keys.items()}
                groups.append((byte, scope, variable, keys))
                price += len(set(keys.values()))
                if sample:
                    root.append((scope, costs))
            self.roots.append(root)
            self.details.append(groups)
            self.prices.append(price)

    def menu(self, work):
        return minimum_entries(self, work, prices=self.prices)


def family(pairs, stable, profile, work):
    fixed, clauses = providers(pairs, stable)
    all_keys = fixed | clauses.keys()
    tables, models, menus = {}, {}, {}
    for n in sorted(set(map(len, all_keys))):
        lo = {k for k in fixed if len(k) == n}
        hi = {k for k in all_keys if len(k) == n}
        t = tables[n] = FileDictionary(n, lo, hi, profile.get(n, {}), work)
        model = models[n] = FileCosts(t, clauses, work)
        menus[n] = model.menu(work)
    return tables, models, menus


def pinned(work):
    dictionaries, profile = recover_files()
    flags, pairs, stable = contributions(dictionaries)
    require(len(flags) == 151)
    old = assemble(pairs, stable, 0)
    new = assemble(pairs, stable, -1)
    require((len(old), len(new), len(old ^ new)) == (1161, 1763, 642))
    return flags, pairs, stable, *family(pairs, stable, profile, work)


def expanded(models, menus, origin, work):
    """Reindex local tables before inversion. Constants omit the common mass."""
    for n, model in models.items():
        for j in menus[n]:
            terms = [(m, {x: row[x ^ (origin & m)] for x in row})
                     for m, row in model.roots[j]]
            yield polynomial(terms, work)
