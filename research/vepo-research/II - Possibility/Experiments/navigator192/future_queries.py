"""Identify changes visible to each Rust spelling query at legal group boundaries."""

from collections import Counter

from atomic_groups import Groups, union
from guarded_reach import Diagram, digit, guarded_graph
from order_blocks import Work
from products import bits
from trace_model import observe


def compile_sources(old, new):
    groups = Groups.compile(old, new)
    choices = {p: list(dict.fromkeys((old.get(p, b""), new.get(p, b""))))
               for p in sorted(old.keys() | new.keys())}
    if groups.paths != [p for p, v in choices.items() if len(v) > 1]:
        raise ValueError("file lists disagree")
    inputs = {p: [v for v in versions if v] for p, versions in choices.items() if any(versions)}
    calls, stats = set(), Counter()

    def record(path, raw, name):
        if path.startswith("crates/vepo-cli/") and raw == new.get(path):
            calls.add(name)

    ids, rows = observe(inputs, stats, record)
    for table in rows.values():
        for p, variants in table.items():
            lookup = dict(zip(inputs[p], variants, strict=True))
            lookup[b""] = ((), 0)
            table[p] = [lookup[v] for v in choices[p]]
    roots = {name.decode(): ids[name] for name in sorted(calls & ids.keys())
             if any(v[-1][0] for v in rows[ids[name]].values())}
    _, graph, masks = guarded_graph(ids, rows, groups.paths)
    owner = {b.bit_length(): i for i, unit in enumerate(groups.units, 1) for b in bits(unit)}
    arcs = [sorted({(v, (owner[t] if t > 0 else -owner[-t]) if t else 0)
                    for v, t in out}) for out in graph]
    return Queries(groups, roots, arcs, [groups.project(m) for m in masks]), stats


def active(t, x):
    return not t or bool(x & digit(abs(t))) == (t > 0)


class Queries:
    """Graph vertices start at zero. Guard literals start at one."""

    def __init__(self, groups, roots, arcs, masks):
        self.a = groups
        self.roots = roots
        self.catalog = union(roots.values())
        self.arcs = arcs
        self.masks = masks
        self.work = Work()
        self.seeds = {b: sum(1 << i for i, m in enumerate(masks) if m & b)
                      for b in groups.pred}
        self.work.charge("seed_tests", len(groups.ids) * len(masks))
        self.visible, self.always = self.classify()

    def observe(self, x, batch):
        """Return exact local answer identifiers relative to the shared graph."""
        if batch < 0 or batch & ~self.catalog:
            raise ValueError("invalid query batch")
        todo = batch
        seen = read = 0
        while todo:
            b = todo & -todo
            seen |= b
            j = b.bit_length() - 1
            read |= self.masks[j]
            self.work.charge("walk", 1 + len(self.arcs[j]))
            todo = (todo | union(1 << v for v, t in self.arcs[j] if active(t, x))) & ~seen
        return read, x & read

    def _possible(self, d, node, on, off, goal):
        self.work.charge("satisfiability", 1, 100_000)
        if on & off:
            return False
        if node < 2:
            return node == goal
        i, lo, hi = d.nodes[node]
        b = digit(i)
        return (self._possible(d, lo, on, off | b | self.a.succ[b], goal)
                or self._possible(d, hi, on | b | self.a.pred[b], off, goal))

    def classify(self):
        """Which roots can distinguish a group flip? Which always do?"""
        d = Diagram(len(self.a.ids))
        visible, always = {}, {}
        for b, changed in self.seeds.items():
            visible[b] = always[b] = 0
            if not changed:
                continue
            # Upper endpoint of a legal b-edge. All dependents must be absent.
            on, off = b | self.a.pred[b], self.a.succ[b]
            reverse = [[] for _ in self.arcs]
            for j, out in enumerate(self.arcs):
                self.work.charge("reverse", 1 + len(out))
                for v, t in out:
                    if t and digit(abs(t)) & (on | off):
                        if not active(t, on):
                            continue
                        t = 0
                    reverse[v].append((j, t))
            seeds = [int(bool(m & b)) for m in self.masks]
            reached = d.solve(reverse, seeds)
            by_node = Counter()
            for root in self.roots.values():
                by_node[reached[root.bit_length()-1]] |= root
            for node, roots in by_node.items():
                if node == 0:
                    continue
                if node == 1 or self._possible(d, node, on, off, 1):
                    visible[b] |= roots
                    if node == 1 or not self._possible(d, node, on, off, 0):
                        always[b] |= roots
        self.work.update(nodes=len(d.nodes), apply=len(d.ops), traversed=d.visits)
        return visible, always

    def fixed_at_endpoint(self, new):
        """Return roots that force each digit at one endpoint, including implications."""
        x = self.a.universe if new else 0
        reverse = [0] * len(self.arcs)
        for i, out in enumerate(self.arcs):
            for v, t in out:
                if active(t, x):
                    reverse[v] |= 1 << i
        forced = {}
        for b, changed in self.seeds.items():
            todo = seen = changed
            while todo:
                self.work.charge("endpoint", 1)
                j = todo & -todo
                todo ^= j
                extra = reverse[j.bit_length()-1] & ~seen
                todo |= extra
                seen |= extra
            forced[b] = seen & self.catalog
        order = self.a.succ if new else self.a.pred
        return {b: forced[b] | union(forced[j] for j in bits(order[b])) for b in forced}
