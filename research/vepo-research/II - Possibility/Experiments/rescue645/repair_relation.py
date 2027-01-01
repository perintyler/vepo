"""All nearest caller-preserving repairs over unknown starting assignments."""

from collections import defaultdict
from itertools import product

from caller_diagrams import compact, inverter
from guarded_reach import Diagram
from migration_check import require
from order_blocks import Work
from price_pruning import TRUE, refuted
from repair_rules import apply, labels, scope, synthesize, toggle, toggled, valid


def transversals(failed, work):
    """Generate inclusion-minimal hits, including all sizes before truncation."""
    hits = {frozenset()}
    for row in failed:
        candidates = set()
        for s in hits:
            for i in scope(row):
                work.charge("hit", 1, 200000)
                candidates.add(s | {i})
        hits = set()
        for s in sorted(candidates, key=lambda a: (len(a), sorted(a))):
            work.charge("minimal", len(hits))
            if not any(t <= s for t in hits):
                hits.add(s)
    return hits


def compile_relation(variables, rows, guards, observations, program, work):
    if len(guards) > 10:
        raise OverflowError("too many syntax guards")
    # A patch may satisfy a later guard. It must never create a new failure.
    if any(-t in g for _, patch in program for t in patch for g in guards):
        raise OverflowError("interfering repair triggers")
    neighbors = defaultdict(set)
    touched = defaultdict(set)
    seen = defaultdict(set)
    for row in rows+guards:
        group = scope(row)
        for i in group:
            work.charge("incidence", len(group), 2000000)
            touched[i].add(tuple(row))
            neighbors[i].update(group)
    for pair in observations.values():
        group = scope(pair)
        for i in group:
            work.charge("incidence", len(group), 2000000)
            seen[i].add(tuple(pair))
            neighbors[i].update(group)
    dag = Diagram(max(variables))
    invert = inverter(dag)

    def restrict(u, clauses):
        for row in clauses:
            work.charge("row", len(row))
            clause = 0
            for t in row:
                v = int(t > 0) if abs(t) == TRUE else dag.literal(t)
                clause = dag.apply(clause, v, True)
            u = dag.apply(u, clause)
            if not u:
                break
        return u

    def conditions(changes):
        hard = set().union(*(touched[i] for i in changes))
        for row in sorted(hard, key=lambda r: (len(r), r)):
            yield toggled(row, changes)
        # A toggled conjunct prevents simultaneous truth before and after.
        for pair in sorted(set().union(*(seen[i] for i in changes))):
            yield tuple(-t for t in pair)
            yield tuple(-t for t in toggled(pair, changes))

    roots = defaultdict(int)
    for pattern in product([False, True], repeat=len(guards)):
        failed = [g for flag, g in zip(pattern, guards) if flag]
        good = [g for g in guards if g not in failed]
        forced = tuple(-t for row in failed for t in row)
        if refuted(rows+good, [forced], work)[0]:
            continue
        work["parts"] += 1
        hits = transversals(failed, work)
        k = min(map(len, hits))
        bound = len({abs(t) for c, patch in program if c in failed for t in patch})
        if not k <= bound <= k+1:
            raise OverflowError("uncertified repair radius")
        region = restrict(1, [(t,) for t in forced]+good)
        pool = set()
        for s in hits:
            if len(s) > bound:
                continue
            pool.add(s)
            if len(s) < bound:
                # A strictly necessary extra toggle fixes a constraint that
                # the hit alone would violate. That constraint touches the hit.
                for i in set().union(*(neighbors[t] for t in s)) - s:
                    work.charge("neighbor", 1, 200000)
                    pool.add(s | {i})
        work.charge("pool", len(pool), 200000)
        cover = 0
        for s in sorted(pool, key=lambda a: (len(a), sorted(a))):
            u = region if len(s) == k else dag.apply(region, invert(cover))
            term = restrict(u, conditions(s))
            if term:
                if len(s) == k:
                    cover = dag.apply(cover, term, True)
                roots[s] = dag.apply(roots[s], term, True)
    work.update(created=len(dag.nodes), operations=len(dag.ops))
    invert.cache_clear()
    out, roots = compact(dag, roots)
    support = 0
    for u in roots.values():
        support |= out.supports[u]
    work.update(roots=len(roots), nodes=len(out.nodes), support=support.bit_count())
    return out, roots


class Repairs:
    """The relation is valid only on old models. Reject other queries."""

    def __init__(self, variables, rows, guards, observations):
        self.variables = set(variables)
        self.rows = list(map(tuple, rows))
        self.guards = list(map(tuple, guards))
        self.observations = {i: tuple(r) for i, r in observations.items()}
        require(self.variables and all(0 < i < TRUE for i in self.variables))
        for row in self.rows+self.guards+list(self.observations.values()):
            require(row and 0 not in row and scope(row) <= self.variables)
        self.proof, self.work = Work(), Work()
        self.program = synthesize(self.rows, self.observations, self.guards, self.proof)
        self.dag, self.roots = compile_relation(self.variables, self.rows, self.guards,
                                               self.observations, self.program, self.work)

    def nearest(self, x):
        require(x.keys() == self.variables and all(type(v) is bool for v in x.values()))
        require(valid(x, self.rows))

        def live(u):
            while u > 1:
                i, low, high = self.dag.nodes[u]
                u = high if x[i] else low
            return u == 1

        choices = [s for s, u in self.roots.items() if live(u)]
        require(len(set(map(len, choices))) == 1)
        return sorted(choices, key=sorted)

    def check(self, x, changes):
        y = toggle(x, changes)
        require(valid(y, self.rows+self.guards))
        require(labels(y, self.observations) == labels(x, self.observations))
        return y

    def fallback(self, x):
        y = apply(x, self.program)
        return self.check(x, {i for i in x if x[i] != y[i]})
