"""Compiled activity predicate and certificates on the pinned 16→0 source interval."""

from attached_rules import TRUE
from image_front import signed
from migration_check import require
from order_blocks import Work
from price_pruning import refuted
from repair_rules import labels, scope, toggle, toggled, valid


def signal(j):
    return 6000+j


def definitions(obs):
    rows = set()
    for j, q in obs.items():
        rows.update((-signal(j), i) for i in q)
        rows.add((signal(j), *(-i for i in q)))
    return rows


def implies(rows, targets, work):
    tests = [tuple(-i for i in q) for q in sorted(targets)]
    require(all(refuted(sorted(rows), tests, work)))


class ImagePolicy:
    """The predicate takes a promised image. Rewriting also takes a B representative."""

    def __init__(self, anchor, base, final, callers, chunks, doc):
        self.anchor = anchor.copy()
        self.base, self.final = set(base), set(final)
        self.callers, self.chunks = callers, chunks
        self.obs = {j: tuple(q) for j, (_, q, _) in enumerate(chunks)}
        self.active = labels(anchor, self.obs)
        require(valid(anchor, self.base) and self.base <= self.final)
        require(max(anchor) < 3000 and min(anchor) > 0 and len(chunks) < 3000)
        require(all(self.obs[j] == tuple(q) for j, q in callers.items()))
        require(all(len(q) == 2 and n > 0 for _, q, n in chunks))
        self.records = [(tuple(c), frozenset(d), frozenset(m)) for c, d, m in doc["records"]]
        require(len(self.records) == 3 and len({d for c, d, m in self.records}) == 3)
        self.effects = {(c, d) for c, d, _ in self.records}
        self.paid = set().union(*(d for c, d in self.effects))
        require(self.paid <= self.obs.keys() and self.paid.isdisjoint(callers))
        for c, d, m in self.records:
            require(m <= anchor.keys())
            require(c == (len({chunks[j][0] for j in d}), sum(chunks[j][2] for j in d), len(m)))
        self.pins = {abs(t): t > 0 for t in doc["overwrite"]}
        require(self.pins.keys() <= anchor.keys())
        self.guard = sorted(set(map(tuple, doc["guard"])), key=lambda q: (len(q), q))
        self.support = {abs(t)-signal(0) for q in self.guard for t in q}
        require(self.support <= self.obs.keys() and len(self.support) == len(doc["pairs"]) == 374)
        self.common = self._common()
        self.region = self.common | signed({j: self.obs[j] for j in (206, 1125)}, {1125})
        self.region.add(tuple(-t for j in (1888, 1880, 1882, 1883) for t in self.obs[j]))

    def _common(self):
        """Preimages of the three directed outcomes under their physical masks."""
        terms = {j: self.obs[j] for j in self.paid}
        rows = self.base | signed(terms, self.active)
        for _, delta, mask in self.records:
            rows.update(toggled(r, mask) for r in self.final | signed(terms, self.active ^ delta))
            for j, q in self.obs.items():
                if j not in self.paid and not mask.isdisjoint(scope(q)):
                    off = tuple(-i for i in q)
                    rows.update((off, toggled(off, mask)))
        return rows

    def accepts(self, active):
        return all(any(((abs(t)-6000) in active) == (t > 0) for t in q) for q in self.guard)

    def witness(self, model):
        require(model.keys() == self.anchor.keys() and valid(model, self.base))
        active = labels(model, self.obs)
        if not self.accepts(active):
            return None
        old = model | self.pins
        require(valid(old, self.region) and labels(old, self.obs) == active)
        return old

    def projection(self):
        """Q implies the guard. Conversely the overwrite realizes Q with identical labels."""
        work = Work()
        defs = definitions(self.obs)
        implies(self.region | defs, self.guard, work)
        constants = {i if v else -i for i, v in self.pins.items()} | {TRUE}
        rows = set()
        for q in self.region | defs:
            if constants.isdisjoint(q):
                rows.add(tuple(t for t in q if -t not in constants))
        implies(self.base | defs | set(self.guard), rows, work)
        return work

    def lower_bound(self, pairs):
        """Opposite decisions with disjoint activity differences force separate reads."""
        seen = set()
        work = Work()
        for first, second in pairs:
            work.charge("check", 2*(sum(map(len, self.base)) + 2*len(self.obs)
                                    + sum(map(len, self.guard))))
            x, y = toggle(self.anchor, set(first)), toggle(self.anchor, set(second))
            require(valid(x, self.base) and valid(y, self.base))
            u, v = labels(x, self.obs), labels(y, self.obs)
            require(self.accepts(u) and not self.accepts(v))
            require(seen.isdisjoint(u ^ v))
            seen.update(u ^ v)
        require(len(pairs) == len(self.support) and self.support <= seen)
        return work
