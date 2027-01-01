"""Factor directed edit histograms at a common prerequisite."""

from collections import Counter
from math import comb

from paired_costs import Costs, component, inverse, shift
from products import bits


def split(pred, succ, hub):
    isolated = sum(b for b in pred if not (pred[b] | succ[b]) and b != hub)
    todo = sum(pred) & ~(pred[hub] | hub | isolated)
    graph = {b: pred[b] | succ[b] for b in pred}
    branches = []
    while todo:
        part = component(graph, todo)
        todo ^= part
        if not part & ~succ[hub]:
            branches.append(part)
    return sum(pred) ^ isolated ^ sum(branches), branches, isolated.bit_count()


def choose(pred, work):
    """Score cuts from the order alone, including its complement dual."""
    succ = inverse(pred)
    size = sum(bool(pred[b] | succ[b]) for b in pred)
    best = size, size * size, False, 0
    for dual, (down, up) in enumerate(((pred, succ), (succ, pred))):
        for hub in pred:
            if not (down[hub] | up[hub]):
                continue
            work.charge("cut_vertices", len(pred))
            core, branches, _ = split(down, up, hub)
            # Three extra binary variables as a proxy for five core modes.
            costs = [core.bit_count() + 3] + [part.bit_count() for part in branches]
            if max(costs) < size:
                best = min(best, (max(costs), sum(k*k for k in costs), bool(dual), hub))
    return best[2:]


def core_counts(pred, hub, work):
    """Unrestricted and four conditional costs, all on the same endpoints."""
    diagram = Costs(pred, work)
    down = pred[hub] | hub
    resets = [(diagram.succ[b] | b, 0, 1) for b in bits(down)]
    actions = [(row | b, i, 1) for i, table in enumerate((diagram.succ, pred))
               for b, row in table.items()]
    roots = [diagram.close(diagram.direct, actions)]
    for free in (False, True):
        # Only consulted with the target hub present, so direct repairs
        # never reset the hub. A branch may supply one free import.
        allowed = [(mask, v, int(not (free and v and mask == down)))
                   for mask, v, fee in actions if (mask, v, fee) not in resets]
        keep = diagram.close(diagram.direct, allowed)
        # Exclude the no-reset alternative by giving it a cost larger
        # than resetting the hub immediately then repairing directly.
        last = shift(diagram.direct, 2 * len(pred) + 5)
        for action in resets:
            last = diagram.relax(last, keep, *action)
        roots.extend((keep, diagram.close(last, actions)))
    return diagram.joint(roots, hub)


def combine_branches(pred, branches, work):
    totals = {(False, False, (0, 0)): 1}
    for mask in branches:
        local = {b: pred[b] & mask for b in bits(mask)}
        diagram = Costs(local, work)
        root = diagram.distances(local)
        counts = diagram.joint([root, root], mask, branch=True)
        updated = Counter()
        for (x, y, (start, empty)), n in totals.items():
            work.charge("branch_products", len(counts))
            for (u, v, (a, b)), m in counts.items():
                updated[x or u, y or v, (start + a, empty + b)] += n*m
                if len(updated) + len(totals) > 250_000:
                    raise OverflowError("branch table limit")
        totals = updated
    return totals


def factored(pred, hub, work):
    body, branches, isolated = split(pred, inverse(pred), hub)
    core = core_counts({b: pred[b] & body for b in bits(body)}, hub, work)
    totals = combine_branches(pred, branches, work)
    counts = Counter()
    for (x, y, (full, keep, wipe, free_keep, free_wipe)), n in core.items():
        work.charge("joins", len(totals))
        for (u, v, (start, empty)), m in totals.items():
            if (u and not x) or (v and not y):
                continue
            if not y:
                cost = full
            elif v:
                cost = min(free_keep + start, free_wipe + empty)
            else:
                cost = min(keep + start, wipe + empty)
            counts[cost] += n*m
    result = Counter()
    for cost, count in counts.items():
        for i in range(isolated + 1):
            result[cost + i] += count * comb(isolated, i) * (1 << isolated)
    return result


def distribution(pred, work, threshold=40):
    """Count minimum lengths on all ordered pairs. Refuse oversized diagrams."""
    dual, hub = choose(pred, work) if len(pred) > threshold else (False, 0)
    if hub:
        counts = factored(inverse(pred) if dual else pred, hub, work)
    else:
        diagram = Costs(pred, work)
        records = diagram.joint([diagram.distances(pred)])
        counts = {cost: n for (_, _, (cost,)), n in records.items()}
    return dict(sorted(counts.items())), dict(dual=dual, hub=hub.bit_length() or None)
