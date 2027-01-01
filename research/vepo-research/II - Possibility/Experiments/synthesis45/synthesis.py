"""Find a lexically legal hunk combination nearest a third Rust source tree."""

import argparse
import json
from dataclasses import asdict, dataclass
from heapq import heappop, heappush

from alignment import Budget, best, distance, project
from closure import Work, _cut, _holds
from line_edits import _lines, compile_family, read_snapshot


@dataclass(frozen=True)
class Result:
    lower: int
    upper: int
    mask: int
    unrestricted: int
    nodes: int
    root_bound: int | None
    root_pins: int
    visits: int
    alignment: Budget

    @property
    def exact(self):
        return self.lower == self.upper


def _group(family, target):
    paths = {}
    for path, guard, word in family.blocks:
        sites = paths.setdefault(path, [])
        if guard > 0:
            sites[-1][1].append(word)
        else:
            bit = 1 << (-guard - 1) if guard else 0
            sites.append((bit, [word]))
    for path in sorted(target):
        paths.setdefault(path, [])
    return paths


def _reachable(adj, n, gap, reverse, work):
    """Necessary pins for strict improvement, via high-capacity residual arcs."""
    todo = [n + int(reverse)]
    seen = set(todo)
    while todo:
        u = todo.pop()
        for v, cap, back in adj[u]:
            work.visit()
            if reverse:
                cap = adj[v][back][1]
            if cap >= gap and v not in seen:
                seen.add(v)
                todo.append(v)
    return sum(1 << v for v in seen if v < n)


def _solve(n, rules, paths, targets, limit, budget):
    """Internal solver on compiled sites. Both uniform masks must be legal."""
    active = sum({1 << (abs(i) - 1) for rule in rules for i in rule})
    costs = {}
    minima = {p: project(q, targets[p], active, costs, budget) for p, q in paths.items()}
    raw = sum(minima.values())
    constant = raw + sum(x for x, y in costs.values())
    gains = [0] * n
    for bit, (x, y) in costs.items():
        gains[bit.bit_length() - 1] = x - y

    # A legal fallback covers even a zero-node search.
    incumbent = 0
    upper = sum(distance([c for _, arms in q for c in arms[0]], targets[p], budget)
                for p, q in paths.items())
    work = Work(max_subproblems=limit, max_visits=10_000_000)
    heap = [(raw, 0, 0)]
    root_bound = None
    root_pins = 0
    while heap and heap[0][0] < upper and work.subproblems < limit:
        bound, on, off = heappop(heap)
        cut = _cut(gains, rules, on, off, work)
        if cut is None:
            continue
        value, chosen, adj, pending = cut
        relaxed = constant - value
        if work.subproblems == 1:
            root_bound = relaxed
        bound = max(bound, relaxed)
        if bound >= upper:
            continue
        violated = next((c for c in pending if not _holds(c, chosen)), None)
        if violated:
            # _cut has removed assigned literals from every pending clause.
            split = 1 << (abs(violated[0]) - 1)
        else:
            score = 0
            excess = []
            for p, sites in paths.items():
                val, bits = best(sites, targets[p], active, chosen, budget)
                chosen |= bits
                score += val
                paid = minima[p] + sum(costs[b][bool(b & chosen)]
                                       for b, _ in sites if b in costs)
                if val < paid:
                    raise ArithmeticError("invalid lower bound")
                if val > paid:
                    excess.append(p)
            if score < upper:
                upper, incumbent = score, chosen
            if bound >= upper:
                continue

            # Use the gap to this flow, even when an ancestor gave a better bound.
            gap = upper - relaxed
            on |= _reachable(adj, n, gap, False, work)
            off |= _reachable(adj, n, gap, True, work)
            if (on & ~chosen) or (off & chosen):
                raise ArithmeticError("inconsistent residual pins")
            pinned = on | off
            if work.subproblems == 1:
                root_pins = pinned.bit_count()
            residual = 0
            split = 0
            for p in excess:
                sites = paths[p]
                val, _ = best(sites, targets[p], pinned, on, budget, subtract=costs)
                if val < minima[p]:
                    raise ArithmeticError("negative residual")
                residual += val - minima[p]
                if not split:
                    split = next((b for b, _ in sites if b & active and not b & pinned), 0)
            bound = max(bound, relaxed + residual)
            if bound >= upper:
                continue
            if not split:
                raise ArithmeticError("fixed excess must close the bound")

        heappush(heap, (bound, on | split, off))
        heappush(heap, (bound, on, off | split))

    lower = min(upper, heap[0][0]) if heap else upper
    return Result(lower, upper, incumbent, raw, work.subproblems, root_bound,
                  root_pins, work.arc_visits, budget)


def synthesize(old, new, target, *, max_nodes=16):
    """Return bounds and one checked mask. Use bounded, trusted path-to-byte maps.

    Node exhaustion preserves the interval. Input, flow and alignment work
    limits raise OverflowError. No selected source is written or executed.
    """
    if type(max_nodes) is not int or not 0 <= max_nodes <= 5000:
        raise ValueError("expected a search limit between 0 and 5000")
    for snapshot in (old, new, target):
        if len(snapshot) > 10000 or sum(map(len, snapshot.values())) > 16 * 1024**2:
            raise OverflowError("snapshot limit")
        for buf in snapshot.values():
            if buf.count(b"\n") + int(bool(buf) and not buf.endswith(b"\n")) > 15000:
                raise OverflowError("record limit")
    family = compile_family(old, new)
    paths = _group(family, target)
    targets = {p: _lines(target.get(p, b"")) for p in paths}
    budget = Budget()
    result = _solve(len(family.gains), family.clauses, paths, targets, max_nodes, budget)
    witness = family.materialize(result.mask)
    check = sum(distance(_lines(witness.get(p, b"")), targets[p], budget) for p in paths)
    if (check != result.upper or result.lower > check
            or any(not _holds(c, result.mask) for c in family.clauses)):
        raise ArithmeticError("invalid synthesis result")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("old", "new", "target"):
        parser.add_argument(name)
    parser.add_argument("--max-nodes", type=int, default=16)
    args = parser.parse_args()
    refs = [args.old, args.new, args.target]
    result = synthesize(*(read_snapshot(ref) for ref in refs), max_nodes=args.max_nodes)
    data = asdict(result)
    data.update(mask=hex(result.mask), exact=result.exact, revisions=refs)
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
