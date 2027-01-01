"""Choose a migration proof from a shared core or an individual change."""

from migration_check import require, verify
from migration_order import Budget, Scheduler
from order_blocks import Costs, Work
from order_edges import Edges
from order_total import Proof, solve
from products import bits


def peel(s):
    """Maximize the minimum direct forced count over nonempty cores."""
    core = s.universe
    forced = {b: s.forced(core, b) for b in bits(core)}
    best = (0, 0)
    while core:
        s.charge("peeling", len(forced)+len(s.old))
        val, drop = min((v, b) for b, v in forced.items())
        best = max(best, (val, core))
        core ^= drop
        del forced[drop]
        for a, b in zip(s.old, s.new, strict=True):
            if not a & drop:
                continue
            # The row stops forcing j precisely when its last remaining
            # old member other than j has just been removed.
            rest = a & core
            lost = b & (rest if rest else core)
            if rest.bit_count() <= 1:
                s.charge("peeling", lost.bit_count())
                for j in bits(lost):
                    forced[j] -= 1
    return best


def strengthen(s, plan):
    direct, core = peel(s)
    if not core:
        return plan
    pairs = {}
    lower = plan["upper"]
    for j in bits(core):
        value = s.forced(core, j)
        if value < lower:
            packing = s.pack(core, j)
            pairs[str(j.bit_length())] = packing
            lower = min(lower, value+len(packing))
    require(lower >= direct)
    if lower > plan["lower"]:
        return dict(plan, lower=lower, core=core, pairs=pairs)
    return plan


def pivot_proof(s, edges, peak, saved=None):
    """Rebuild the whole edge set, even when checking supplied block proofs."""
    work = edges.work
    cuts = edges.solve(peak, emit=True)
    require(cuts)
    j = edges.pivot
    a, b = Costs(s.start, s.finish, work), Costs(s.finish, s.start, work)
    proof = Proof(saved["blocks"] if saved is not None else None)
    best = None
    for x in cuts:
        require(max(a.cost(x), a.cost(x | j)) == peak)
        y = s.universe ^ edges.null ^ j ^ x
        left, first = proof.segment(a, 0, x)
        right, last = proof.segment(b, 0, y)
        if saved is None and (best is None or left+right <= best[0]):
            order = list(bits(edges.null))+first+[j]+last[::-1]
            prefix = 0
            values = [0]
            for i in order:
                prefix |= i
                values.append(a.cost(prefix))
            row = left+right, max(values), order, values
            best = row if best is None else min(best, row)
        elif saved is not None:
            best = min(best, (left+right,)) if best else (left+right,)
    require(proof.next == len(proof.records))
    if saved is None:
        if best[1] != peak:
            return None
        paths = [s.paths[i.bit_length()-1] for i in best[2]]
        plan = dict(order=paths, misses=best[3], upper=peak, lower=peak, pivot=j)
    else:
        plan = saved["plan"]
        require(plan["pivot"] == j and type(plan["lower"]) is int and plan["lower"] == peak)
    # The edge equality above proves the lower bound. Use the original
    # direct prefix verifier with its core lower bound disabled.
    verify(s.paths, s.old, s.new, dict(plan, lower=0, core=0, pairs={}), s.charge)
    require(sum(plan["misses"]) == best[0])
    return dict(plan=plan, total=best[0], blocks=proof.records, work=work)


def optimize(paths, old, new):
    budget = Budget()
    s = Scheduler(paths, old, new, budget)
    plan = s.solve()
    attempts = []
    work = Work()
    if plan["lower"] < plan["upper"]:
        plan = strengthen(s, plan)
    verify(paths, old, new, plan, budget.charge)
    lower = plan["lower"]
    if lower == plan["upper"]:
        try:
            result = solve(paths, old, new, plan)
            return dict(result, status="certified", method="core", construction=budget)
        except (ValueError, OverflowError) as error:
            if isinstance(error, ValueError) and str(error) != "no witness reaches both bounds":
                raise
            attempts.append(str(error))
    try:
        scores = {j: min(s.cost(j), s.cost(s.universe ^ j)) for j in bits(s.universe)}
        pivot = max(scores, key=lambda i: (scores[i], -i))
        edges = Edges(s, pivot, work)
        bound = edges.minimum(min(plan["upper"], scores[pivot]))
        lower = max(lower, bound)
        if bound == lower:
            result = pivot_proof(s, edges, bound)
            if result is not None:
                return dict(result, status="certified", method="pivot", construction=budget,
                            attempts=attempts)
            attempts.append("minimum relaxed total lacks a matching peak witness")
        else:
            attempts.append("pivot lower bound weaker than core")
    except OverflowError as error:
        attempts.append(str(error))
    return dict(status="unresolved", lower=lower, upper=plan["upper"], incumbent=plan,
                construction=budget, work=work, attempts=attempts)


def check(paths, old, new, saved):
    require(saved["status"] == "certified" and isinstance(saved["blocks"], list))
    require(type(saved["total"]) is int)
    plan = saved["plan"]
    if saved["method"] == "core":
        result = solve(paths, old, new, plan, saved["blocks"])
    else:
        require(saved["method"] == "pivot" and type(plan["upper"]) is int)
        budget = Budget()
        s = Scheduler(paths, old, new, budget)
        edges = Edges(s, plan["pivot"], Work())
        result = pivot_proof(s, edges, plan["upper"], saved)
        result["peak_work"] = budget
    require(saved["total"] == result["total"])
    return dict(verified=True, peak=plan["upper"], total=result["total"],
                work=result["work"], peak_work=result["peak_work"])
