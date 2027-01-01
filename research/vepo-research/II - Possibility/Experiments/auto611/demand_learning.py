"""Learn necessary payment clauses from unit and resolution contradictions."""

from collections import defaultdict
from functools import cache
from itertools import chain, product
from math import prod

from attached_rules import TRUE
from caller_diagrams import certify, compact, facts, inverter, propagate_unpaid
from caller_propagation import PAY
from caller_resolution import eliminate, fill, residual, resolvent
from migration_check import require
from payment_search import optimize
from preference_cores import simplify_units


def witness(dag, u, work):
    require(u)
    mask = 0
    while u >= 2:
        work.charge("path", 1)
        i, lo, hi = dag.nodes[u]
        if not lo:
            mask |= 1 << (i-1)
        u = lo or hi
    return mask


def holds(dag, u, mask):
    while u >= 2:
        i, lo, hi = dag.nodes[u]
        u = hi if mask >> (i-1) & 1 else lo
    return bool(u)


class Proof:
    """Replay one failed input, collecting only premises used to refute it."""

    def __init__(self, dag, base, history, rows, mask, work):
        self.dag, self.mask, self.work = dag, mask, work
        self.base, self.history, self.rows = base, history, rows
        self.payers = set()
        self.conditions = set()
        self.known = set()
        self.used = []

    def active(self, entries):
        # The first cumulative root containing this mask precedes all its uses.
        for u, reason in entries:
            self.work.charge("reasons", 1)
            if holds(self.dag, u, self.mask):
                return reason
        raise ValueError("missing active proof")

    def explain(self, t):
        if t in self.known:
            return
        self.work.charge("trace", 1)
        if -TRUE < t <= -PAY:
            self.payers.add(-t-PAY)
        elif holds(self.dag, self.base.get(t, 0), self.mask):
            self.conditions.add(t)
        else:
            row = self.active(self.history[t])
            require(t in row)
            self.strip(row, (t,))
        self.known.add(t)

    def strip(self, row, rest):
        require(row in self.rows and set(rest) <= set(row))
        self.work.charge("proof", 1)
        for t in row:
            if t not in rest:
                self.explain(-t)
                require(-t in self.known)
        self.used.append(row)

    def resolve(self, origins):
        seen = set()

        def replay(row):
            if row in seen:
                return
            origin = self.active(origins[row])
            if len(origin) == 1:
                self.strip(origin[0], row)
            else:
                pivot, a, b = origin
                require(row == resolvent(a, b, pivot))
                replay(a)
                replay(b)
            seen.add(row)

        replay(())


def replacements(proof, providers, conflicts):
    """Each substitute must supply every physical body used from that payer."""
    choices = {j: [] for j in sorted(proof.payers)}
    for row in proof.used:
        for t in row:
            if PAY <= t < TRUE:
                choices[t-PAY].append(providers[frozenset(row) - {t}])
    options = [sorted(set.intersection(*bodies)) for bodies in choices.values()]
    if (conflicts > 30 and len(options) > 2) or prod(map(len, options)) > 256:
        yield tuple(choices)
        return
    for selected in product(*options):
        yield tuple(sorted(set(selected)))


def learn(dag, base, payment, history, rows, prefs, guards, direct, origins, fail, work):
    sources = {tuple(sorted(set(row))) for row in rows}
    providers = defaultdict(set)
    for i, group in enumerate(prefs):
        for row in group:
            providers[frozenset(row)].add(i)
    inv = inverter(dag)

    @cache
    def exchange(conditions, unpaid):
        work.charge("exchange", 1, 600)
        units = [(t,) for t in conditions] + [(-PAY-i,) for i in unpaid]
        result = simplify_units(rows + units, work)
        if result is None:
            require(unpaid)
            return [unpaid]
        return [tuple(sorted((*unpaid, t-PAY))) for t in sorted(result[0])
                if PAY <= t < TRUE]

    def insert(row, region):
        require(row)
        guards[row] = dag.apply(guards.get(row, 0), region, True)

    def improve(proof, guard, conditions, payers):
        for row in replacements(proof, providers, len(direct)):
            work.charge("replace", 1, 10000)
            insert(row, guard)
        if len(direct) <= 2 and 1 < len(payers) <= 4:
            implied = {row[0] for row in exchange(conditions, ())}
            for j in payers:
                others = tuple(i for i in payers if i != j)
                for row in exchange(conditions, others):
                    if implied.isdisjoint(row):
                        work.charge("substitutions", 1, 100000)
                        insert(row, guard)

    for row, region in chain(direct, [(None, fail)]):
        while region:
            mask = witness(dag, region, work)
            proof = Proof(dag, base, history, sources, mask, work)
            if row is None:
                work.charge("deep", 1, 2000)
                proof.resolve(origins)
            else:
                work.charge("cuts", 1, 10000)
                proof.strip(row, ())
            if not proof.payers:
                raise ValueError("infeasible demands")
            conditions = tuple(sorted(proof.conditions))
            payers = tuple(sorted(proof.payers))
            guard = 1
            for t in conditions:
                guard = dag.apply(guard, base[t])
            covered = guard
            for j in payers:
                covered = dag.apply(covered, inv(payment.get(j, 0)))
            require(holds(dag, covered, mask))
            if row is None:
                insert(payers, guard)
            else:
                improve(proof, guard, conditions, payers)
            require(payers in guards)
            region = dag.apply(region, inv(covered))
    exchange.cache_clear()
    inv.cache_clear()


def synthesize(variables, clauses, demands, prefs, weights, work):
    """Construct minimum-loss witnesses for all subsets of jointly feasible inputs."""
    require(all(type(i) is int and 0 < i < PAY for i in variables))
    require(len(prefs) == len(weights) and PAY + len(prefs) < TRUE)
    require(all(type(w) is int and w > 0 for w in weights))
    for row in chain(clauses, demands, *prefs):
        require(all(type(t) is int and (abs(t) == TRUE or abs(t) in variables)
                    for t in row))
    rows = list(clauses) + [tuple(c) + (PAY+i,) for i, group in enumerate(prefs)
                            for c in group]
    dag, base = facts(rows, demands, work)
    guards = {}
    for step in range(1, 36):
        dag, roots = compact(dag, base | guards)
        base = {t: roots[t] for t in base}
        guards = {r: roots[r] for r in guards}
        forced = {t-PAY: u for t, u in base.items() if PAY <= t < TRUE}
        payment = optimize(dag, guards, forced, weights, work)
        history = defaultdict(list)
        known = propagate_unpaid(dag, base, payment, len(prefs), rows, work, history)
        pending, origins, direct = residual(dag, known, payment, rows, work)
        order, fail = eliminate(dag, pending, origins, work)
        if not direct and not fail:
            x = fill(dag, order, known, variables)
            certify(dag, x, payment, clauses, demands, prefs, forced, guards, work)
            work.update(passes=step, guards=len(guards))
            work.charge("constructed", len(dag.nodes))
            work.charge("apply", len(dag.ops))
            return compact(dag, x | {PAY+i: u for i, u in payment.items() if u})
        learn(dag, base, payment, history, rows, prefs, guards, direct, origins, fail, work)
        work.charge("constructed", len(dag.nodes))
        work.charge("apply", len(dag.ops))
    raise OverflowError("caller learning pass limit")
