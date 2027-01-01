"""Verify the minimum peak excess of a 642-step spelling migration."""

from collections import defaultdict
import json
from pathlib import Path

from spelling_cost import Dictionary, Work, bits, convolve
from spelling_source import recover, require


def product(curves, omitted, work):
    result = [0]
    for k, c in curves.items():
        if k not in omitted:
            result = convolve(result, c, work)
    return result


def extendible(table, best, other, limit, horizon, work):
    """Return viable local masks by reverse step, not just by local size."""
    cost = {}
    layers = [{0}]
    require(horizon < len(other))
    for step in range(1, horizon+1):
        previous = layers[-1]
        candidates = previous.copy()
        for x in previous:
            work.charge("local_moves", table.optional.bit_count()-x.bit_count())
            candidates.update(x | b for b in bits(table.optional ^ x))
        live = set()
        for x in candidates:
            if x not in cost:
                work.charge("local_costs", sum(map(len, table.roots)))
                cost[x] = table.choose(table.new ^ x)[0]
            outside = step - x.bit_count()
            if cost[x] + other[-1-outside] <= best[-1-step] + limit:
                live.add(x)
        work.charge("layer_entries", len(live), 2_000_000)
        layers.append(live)
    # The other lengths can advance while the local mask remains unchanged.
    for step in reversed(range(horizon)):
        after = layers[step+1]
        allowed = after.copy()
        for x in after:
            work.charge("return_moves", x.bit_count())
            allowed.update(x ^ b for b in bits(x))
        layers[step].intersection_update(allowed)
    return layers, cost


def obstruction(tables, curves, best, limit, work, tracked=(5, 6, 7, 8),
                horizon=100, stop=28):
    """Every full order must survive this relaxation. A survivor is inconclusive."""
    require(len(set(tracked)) == len(tracked) and 0 < stop <= horizon)
    other = product(curves, tracked, work)
    require(stop < len(other))
    domains = []
    for k in tracked:
        rest = product(curves, {k}, work)
        domains.append(extendible(tables[k], best, rest, limit, horizon, work))
    current = {(0,)*len(tracked)}
    sizes = [1]
    for step in range(1, stop+1):
        # Precompute all viable local one-bit advances from the previous layer.
        edges = []
        for layers, _ in domains:
            by_parent = defaultdict(list)
            for x in layers[step]:
                for bit in bits(x):
                    by_parent[x ^ bit].append(x)
            edges.append(by_parent)
        following = set()

        def admit(q):
            work.charge("joint_attempts", 1)
            if q in following:
                return
            outside = step
            total = 0
            for x, (layers, costs) in zip(q, domains, strict=True):
                if x not in layers[step]:
                    return
                outside -= x.bit_count()
                total += costs[x]
            require(outside >= 0)
            if total + other[-1-outside] <= best[-1-step] + limit:
                following.add(q)
                if len(following) > 150_000:
                    raise OverflowError("joint frontier")

        for q in current:
            admit(q)
            for j, x in enumerate(q):
                for y in edges[j].get(x, ()):
                    admit(q[:j] + (y,) + q[j+1:])
        current = following
        sizes.append(len(current))
        if not current:
            return sizes
    return sizes


def replay(tables, order, best):
    """Replay each changed dictionary on every weighted query at its length."""
    keys = {k: t.old for k, t in tables.items()}
    seen = set()
    values = {k: t.replay(keys[k]) for k, t in tables.items()}
    scores = [sum(values.values())]
    for word in order:
        k = len(word)
        t = tables[k]
        bit = t.index[word]
        require(word not in seen and bit & t.optional)
        seen.add(word)
        keys[k] ^= bit
        values[k] = t.replay(keys[k])
        scores.append(sum(values.values()))
    require(all(keys[k] == t.new for k, t in tables.items()))
    gaps = [z-b for z, b in zip(scores, best, strict=True)]
    require(min(gaps) == 0 and gaps[0] == gaps[-1] == 0)
    return gaps


def main():
    old, new, profile = recover()
    order = [x.encode("ascii") for x in json.loads(
        Path(__file__).with_name("spelling_order.json").read_text())]
    require(set(order) == old ^ new and len(order) == len(set(order)))
    work = Work()
    tables = {}
    for n in sorted(set(map(len, old | new))):
        tables[n] = Dictionary(n, {s for s in old if len(s) == n},
                               {s for s in new if len(s) == n}, profile[n], work)
    curves = {n: table.curve() for n, table in tables.items()}
    best = product(curves, set(), work)
    gaps = replay(tables, order, best)
    peak = max(gaps)
    require(peak > 0)
    frontier = obstruction(tables, curves, best, peak-1, work)
    require(frontier[-1] == 0)
    print(json.dumps(dict(changes=len(order), old=best[0], new=best[-1],
                          peak=peak, step=gaps.index(peak), sum_regret=sum(gaps),
                          rejected=peak-1, reverse_frontier=frontier, work=dict(work)),
                     sort_keys=True))


if __name__ == "__main__":
    main()
