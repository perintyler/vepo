"""Certify a strict benefit from one workload bit during spelling migration."""

from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re

from spelling_cost import Dictionary, Work, bits
from spelling_schedule import product, replay
from spelling_source import DIGESTS, REFS, read_snapshot, recover, require


def profiles():
    old, new, newer = recover()
    files = read_snapshot(REFS[0])
    pairs = sorted((path, sha256(data).hexdigest()) for path, data in files.items())
    require(sha256(json.dumps(pairs).encode()).hexdigest() == DIGESTS[0])
    older = defaultdict(Counter)
    for data in files.values():
        for match in re.finditer(rb"\b([a-zA-Z_]\w*)[ \t]*\(", data):
            word = match[1]
            older[len(word)][word] += 1
    require(sum(map(Counter.total, older.values())) == 65205)
    return old, new, older, newer


def tables(data, u, v, work):
    old, new, a, b = data
    result = {}
    for n in sorted(set(map(len, old | new))):
        first, last = a.get(n, {}), b.get(n, {})
        weights = {s: u*first.get(s, 0) + v*last.get(s, 0)
                   for s in sorted(set(first) | set(last))}
        result[n] = Dictionary(n, {s for s in old if len(s) == n},
                               {s for s in new if len(s) == n}, weights, work)
    return result


def optimum(t, work, omitted=()):
    curves = {n: d.curve() for n, d in t.items() if n not in omitted}
    return product(curves, (), work)


def trained(data, order, reverse, work):
    # Bound the entire secondary total, including count-optimal alternatives.
    radix = 1 + max(sum(n*sum(c.values()) for n, c in profile.items())
                    for profile in data[2:])
    t = tables(data, 1 if reverse else radix, radix if reverse else 1, work)
    best = optimum(t, work)
    gaps = replay(t, order, best)
    costs = [divmod(x+y, radix) for x, y in zip(best, gaps, strict=True)]
    return [x//radix for x in best], costs


def interval_peak(best, costs, middle):
    # Primary endpoint, then twice the midpoint excess of that same tree.
    edge = [p-x for (p, q), x in zip(costs, best, strict=True)]
    center = [p+q-z for (p, q), z in zip(costs, middle, strict=True)]
    require(min(edge) == 0 and min(center) >= 0)
    return max(edge), edge.index(max(edge)), max(center)


def static_layers(local, outside, bound, work, horizon):
    """Necessary states for any workload-independent schedule, by reverse step."""
    require(0 <= horizon < min(len(outside), len(bound)))
    require(len(bound) == len(outside) + local.optional.bit_count())
    states = {0}
    costs = {}
    sizes = []
    for step in range(horizon+1):
        candidates = states.copy()
        if step:
            for x in states:
                work.charge("moves", (local.optional ^ x).bit_count())
                candidates.update(x | bit for bit in bits(local.optional ^ x))
                if len(candidates) > 150_000:
                    raise OverflowError("projected frontier")
        states = set()
        for x in candidates:
            if x not in costs:
                work.charge("term_reads", sum(map(len, local.roots)))
                costs[x] = local.choose(local.new ^ x)[0]
            j = step - x.bit_count()
            require(j >= 0)
            if costs[x] + outside[-1-j] <= bound[-1-step]:
                states.add(x)
        sizes.append(len(states))
        if not states:
            break
    return sizes


def certify(data, order, limit=758, horizon=97):
    old, new = data[:2]
    require(set(order) == old ^ new and len(set(order)) == len(order))
    phases = [Work() for _ in range(4)]
    a, first = trained(data, order, False, phases[0])
    b, last = trained(data, order, True, phases[1])
    middle = optimum(tables(data, 1, 1, phases[2]), phases[2])
    results = interval_peak(a, first, middle), interval_peak(b, last, middle)
    require(all(edge <= limit and center <= 2*limit for edge, _, center in results))
    # A fixed tree must meet both endpoint bounds with its own pair of costs.
    t = tables(data, 9, 7, phases[3])
    outside = optimum(t, phases[3], {6})
    bound = [9*x + 7*y + 16*limit for x, y in zip(a, b, strict=True)]
    sizes = static_layers(t[6], outside, bound, phases[3], horizon)
    require(sizes[-1] == 0)
    return results, sizes, phases


def main():
    path = Path(__file__).with_name("spelling_bit_order.json")
    order = [s.encode("ascii") for s in json.loads(path.read_text())]
    results, sizes, phases = certify(profiles(), order)
    print("endpoint peak, first step, twice midpoint peak", results)
    print("reverse steps", len(sizes)-1, "last sizes", sizes[-4:])
    for name, work in zip(("older", "newer", "midpoint", "static"), phases, strict=True):
        print(name, dict(work))


if __name__ == "__main__":
    main()
