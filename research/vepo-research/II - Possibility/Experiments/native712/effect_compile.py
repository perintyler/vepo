"""Compile potentially efficient visible repairs for all positive occurrence prices."""

from collections import Counter

from attached_rules import TRUE
from effect_diagram import EffectDiagram, EMPTY, UNIT
from image_front import signed
from lift_constraints import components, constraints, reachable, restrict
from migration_check import require
from order_blocks import Work
from preference_cores import simplify_units
from repair_rules import holds, labels, valid


def encode(model, base, final, callers, chunks, work):
    """Represent two endpoints in flip coordinates relative to the same input."""
    obs = {j: tuple(q) for j, (_, q, _) in enumerate(chunks)}
    require(set(map(tuple, callers.values())) <= set(obs.values()))
    require(valid(model, base))
    cnf, _ = constraints(model, final, callers, [], work)
    rows = set(cnf)
    fixed, residual = simplify_units(sorted(set(base) | signed(obs, labels(model, obs))), work)
    require(all(holds(model, t) for t in fixed))
    hidden = sorted(model.keys() - set(map(abs, fixed)))
    index = max(model, default=0)+1
    old = {i: index+j for j, i in enumerate(hidden)}
    mismatch = set(model) - old.keys()
    for clause in residual:
        work.charge("old", len(clause), 2000000)
        if not any(-t in clause for t in clause):
            rows.add(frozenset(-old[abs(t)] if holds(model, t) else old[abs(t)] for t in clause))
    for i, bit in old.items():
        pay = bit+len(old)
        mismatch.add(pay)
        rows.update((frozenset((-i, bit, pay)), frozenset((i, -bit, pay))))
    index += 2*len(old)

    # Every nonconstant observation has its own flag. Gratuitous flags lose
    # to the same assignment without them for every positive occurrence weight.
    effects = {}
    for j, q in obs.items():
        work.charge("observations", len(q)+1, 1000000)
        terms = set(q)-{TRUE}
        if not terms or -TRUE in terms or any(-t in terms for t in terms):
            continue
        flag = index+j
        effects[flag] = j
        activity = {-abs(t) if holds(model, t) else abs(t) for t in terms}
        if max(activity) < 0:
            rows.update(frozenset((t, flag)) for t in activity)
        else:
            rows.add(frozenset({-t for t in activity} | {flag}))
    work.charge("rows", sum(map(len, rows)), 2000000)
    return frozenset(rows), mismatch, effects


class EffectFamily:
    """Each trace is one visible change set with its minimum physical mismatch count."""

    def __init__(self, model, base, final, callers, chunks):
        self.schema = tuple((path, tuple(q)) for path, q, _ in chunks)
        self.work = Work()
        self.diagram = EffectDiagram()
        rows, mismatch, effects = encode(model, base, final, callers, chunks, self.work)
        try:
            self.root = self._compile(rows, mismatch, effects)
        except RecursionError as exc:
            raise OverflowError("source depth") from exc
        self.count = self.diagram.sizes[self.root[0]]

    def _compile(self, rows, mismatch, effects):
        work, diagram = self.work, self.diagram
        memo = {}

        def assign(current, pins, depth):
            if depth > 400:
                raise OverflowError("repair depth")
            state = restrict(current, pins, work)
            if state is None:
                return EMPTY
            fixed, residual = state
            tail = visit(reachable(residual, work), depth+1)
            if not tail[0]:
                return EMPTY
            changes = [effects[i] for i in fixed if i in effects]
            head = diagram.singleton(changes, len(fixed & mismatch))
            return diagram.product(head, tail)

        def visit(current, depth):
            if current not in memo:
                work.charge("states", 1, 150000)
                work.charge("cells", sum(map(len, current)), 2000000)
                memo[current] = branch(current, depth)
            return memo[current]

        def branch(current, depth):
            wrong = [row for row in current if min(row) > 0]
            if not wrong:
                return UNIT
            parts = list(components(current, work))
            if len(parts) > 1:
                result = UNIT
                for part in parts:
                    result = diagram.product(result, visit(part, depth+1))
                    if not result[0]:
                        break
                return result
            clause = min(wrong, key=lambda row: (len(row), sorted(row)))
            frequency = Counter(i for row in wrong for i in row)
            pivot = min(clause, key=lambda i: (-frequency[i], i))
            return diagram.choice(assign(current, {pivot}, depth), assign(current, {-pivot}, depth))

        if frozenset() in rows:
            return EMPTY
        current = reachable(rows, work)
        return assign(current, {t for row in current if len(row) == 1 for t in row}, 0)
