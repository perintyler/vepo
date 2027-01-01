"""Compile potentially efficient visible repairs for all positive occurrence prices."""

from collections import Counter
from typing import NamedTuple

from attached_rules import TRUE
from effect_diagram import EffectDiagram, EMPTY, UNIT
from image_front import signed
from lift_constraints import components, constraints, reachable, restrict
from migration_check import require
from order_blocks import Work
from preference_cores import simplify_units
from repair_rules import holds, labels, toggle, valid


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
    return frozenset(rows), mismatch, effects, old


class Trace(NamedTuple):
    """Keep assignments at search nodes, even when diagram edges coincide."""

    edge: tuple
    mask: int
    children: tuple
    fixed: frozenset
    choice: bool


class EffectFamily:
    """Each trace is one visible change set with its minimum physical mismatch count."""

    def __init__(self, model, base, final, callers, chunks):
        self.schema = tuple((path, tuple(q)) for path, q, _ in chunks)
        self.work = Work()
        self.diagram = EffectDiagram()
        rows, mismatch, effects, old = encode(model, base, final, callers, chunks, self.work)
        try:
            self.trace = self._compile(rows, mismatch, effects)
            self.root = self.trace.edge
            self.source = model.copy()
            self.old = old
        except RecursionError as exc:
            raise OverflowError("source depth") from exc
        self.count = self.diagram.sizes[self.root[0]]

    def _compile(self, rows, mismatch, effects):
        work, diagram = self.work, self.diagram
        memo = {}

        def make(edge, children=(), fixed=frozenset(), choice=False):
            work.charge("trace", 1, 150000)
            work.charge("trace_cells", len(children)+len(fixed)+1, 2000000)
            mask = sum(1 << effects[i] for i in fixed if i in effects)
            for child in children:
                require(choice or not mask & child.mask)
                mask |= child.mask
            work.charge("masks", mask.bit_length())
            return Trace(edge, mask, children, fixed, choice)

        empty = make(EMPTY)
        unit = make(UNIT)

        def assign(current, pins, depth):
            if depth > 400:
                raise OverflowError("repair depth")
            state = restrict(current, pins, work)
            if state is None:
                return empty
            fixed, residual = state
            tail = visit(reachable(residual, work), depth+1)
            if not tail.edge[0] or not fixed:
                return tail
            changes = [effects[i] for i in fixed if i in effects]
            head = diagram.singleton(changes, len(fixed & mismatch))
            return make(diagram.product(head, tail.edge), (tail,), fixed)

        def visit(current, depth):
            if current not in memo:
                work.charge("states", 1, 150000)
                work.charge("cells", sum(map(len, current)), 2000000)
                memo[current] = branch(current, depth)
            return memo[current]

        def branch(current, depth):
            wrong = [row for row in current if min(row) > 0]
            if not wrong:
                return unit
            parts = list(components(current, work))
            if len(parts) > 1:
                result = UNIT
                children = []
                for part in parts:
                    item = visit(part, depth+1)
                    if not item.edge[0]:
                        return empty
                    children.append(item)
                    result = diagram.product(result, item.edge)
                return make(result, tuple(children))
            clause = min(wrong, key=lambda row: (len(row), sorted(row)))
            frequency = Counter(i for row in wrong for i in row)
            pivot = min(clause, key=lambda i: (-frequency[i], i))
            a = assign(current, {pivot}, depth)
            b = assign(current, {-pivot}, depth)
            if not a.edge[0]:
                return b
            if not b.edge[0]:
                return a
            return make(diagram.choice(a.edge, b.edge), (a, b), choice=True)

        if frozenset() in rows:
            return empty
        current = reachable(rows, work)
        return assign(current, {t for row in current if len(row) == 1 for t in row}, 0)

    def recover(self, changes, work):
        """Recover a minimum-distance pair by descending the retained search trace."""

        def fee(item, bits):
            work.charge("test", 1)
            if bits & ~item.mask:
                return None
            node, cost = item.edge
            while node >= 2:
                work.charge("read", 1)
                i, low, high = self.diagram.nodes[node]
                if bits >> i & 1:
                    bits ^= 1 << i
                    node, extra = high
                else:
                    node, extra = low
                cost += extra
            return cost if node and not bits else None

        items = tuple(changes)
        require(all(type(i) is int and 0 <= i < len(self.schema) for i in items))
        target = sum(1 << i for i in set(items))
        cost = fee(self.trace, target)
        require(cost is not None)
        selected = set()
        stack = [(self.trace, target)]
        while stack:
            item, bits = stack.pop()
            work.charge("walk", 1)
            work.charge("set", len(item.fixed))
            selected.update(item.fixed)
            if item.choice:
                a, b = item.children
                best = fee(item, bits)
                require(best is not None)
                chosen = a if fee(a, bits) == best else b
                stack.append((chosen, bits))
            else:
                stack.extend((child, child.mask & bits) for child in item.children)
        work.charge("materialize", 2*len(self.source)+len(self.old))
        old = toggle(self.source, {i for i, j in self.old.items() if j in selected})
        new = toggle(self.source, selected)
        return cost, old, new
