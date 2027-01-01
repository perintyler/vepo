"""Prove a candidate total by separating costly first contacts."""

from migration_check import require, verify
from migration_order import Budget, Scheduler
from order_blocks import Costs, Work
from order_portfolio import strengthen
from order_space import transition
from order_total import Proof
from products import bits
from atomic_groups import union


def activation(terms, mask):
    """Minimum total for up to two activation costs over permutations of mask."""
    value = sum(w*(m & mask).bit_count() for m, w in terms)
    if len(terms) <= 1:
        return value
    (a, u), (b, v) = terms
    return value+min(u*(b & mask & ~a).bit_count(), v*(a & mask & ~b).bit_count())


def through(terms, mask, seen):
    rest = mask ^ seen
    pending = [(m, v) for m, v in terms if not m & seen]
    return (activation(terms, seen)+activation(pending, rest)
            + rest.bit_count()*sum(v for m, v in terms if m & seen))


def edges(groups, s, plan, work):
    """Every ideal chain at the certified peak has a surviving transition."""
    for j in bits(plan["core"]):
        interval = transition(s, plan, j)
        if interval is None:
            continue
        lo, hi = interval
        lo |= groups.pred[j]
        lo |= union(groups.pred[k] for k in bits(lo))
        hi &= ~(groups.succ[j] | union(groups.succ[k] for k in bits(s.universe ^ hi)))
        if lo & ~hi:
            continue
        free = hi ^ lo
        work.charge("coarse", 1 << free.bit_count(), 1_000_000)
        q = free
        while True:
            x = lo | q
            if (all(not groups.pred[k] & ~x for k in bits(q))
                    and max(s.cost(x), s.cost(x | j)) <= plan["upper"]):
                work.charge("edges", 1, 100_000)
                yield x, j, s.universe ^ j ^ x
            if not q:
                break
            q = (q-1) & free


def lower(groups, s, plan, proof, work):
    """Look for a strict improvement in a relaxation at the fixed peak."""
    peak = plan["upper"]
    target = sum(plan["misses"])
    forward = Costs(s.start, s.finish, work)
    reverse = Costs(s.finish, s.start, work)
    heavy = [(m, v) for m, v in s.start.items() if 4*v > peak]
    if len(heavy) > 2:
        raise OverflowError("more than two large activations")
    other = s.start.copy()
    for mask, _ in heavy:
        del other[mask]
    residual = Costs(other, s.finish, work)
    for x, j, y in edges(groups, s, plan, work):
        right, _ = proof.segment(reverse, 0, y)
        left, _ = proof.segment(residual, 0, x)
        if left+right+activation(heavy, x) >= target:
            continue
        # Each path to a given set has the same available continuations.
        layer = {0: 0}
        while layer:
            later = {}
            for seen, cost in layer.items():
                work.charge("prefixes", 1, 250_000)
                if left+right+through(heavy, x, seen) >= target:
                    continue
                rest = x ^ seen
                if not any(m & rest and not m & seen for m, _ in heavy):
                    work.charge("tails", 1)
                    tail, _ = proof.segment(forward, seen, rest)
                    if cost+tail+right < target:
                        return False
                    continue
                for k in bits(rest):
                    work.charge("trials", 1)
                    if groups.pred[k] & ~seen:
                        continue
                    nxt = seen | k
                    value = forward.cost(nxt)
                    if value <= peak and (nxt not in later or cost+value < later[nxt]):
                        later[nxt] = cost+value
            layer = later
    require(work["edges"] > 0)
    return True


def certify(groups, up, down, plan, supplied=None):
    budget = Budget()
    s = Scheduler(groups.ids, up, down, budget)
    if supplied is None:
        plan = strengthen(s, plan)
    verify(groups.ids, up, down, plan, budget.charge)
    require(plan["order"] == groups.repair(plan["order"]))
    if plan["lower"] != plan["upper"] or not plan["core"]:
        if supplied is not None:
            raise ValueError("missing tight core")
        return None
    proof = Proof(supplied)
    work = Work()
    if not lower(groups, s, plan, proof, work):
        if supplied is not None:
            raise ValueError("total lower bound too weak")
        return None
    require(proof.next == len(proof.records))
    return dict(status="certified", method="activation", plan=plan, blocks=proof.records,
                total=sum(plan["misses"]), work=work, peak_work=budget)
