"""Check the entire minimax trace coverage curve for the pinned 021 product."""

from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement, product
import json
from math import prod

from products import bits
from trace_model import HERE, PRODUCT, classes, observe, profiles, projections


def size(part):
    return prod(map(len, part))


def refines(a, b):
    return all(any(x & y == x for y in b) for x in a)


def finer(a, b):
    return all(refines(x, y) for x, y in zip(a, b, strict=True))


def lift(primary, targets, stats):
    """Cover several product partitions with one address per primary cell."""
    needed = defaultdict(list)
    for t in targets:
        extra = [i for i, c in enumerate(primary) if not refines(c, t[i])]
        if len(extra) > 1:
            return None
        if extra:
            needed[extra[0]].append(t)
    result = {}
    for i, group in needed.items():
        donors = [j for j, c in enumerate(primary)
                  if j != i and len(c) > 1 and all(len(t[j]) == 1 for t in group)]
        capacity = prod(len(primary[j]) for j in donors)
        cells = sorted({x for t in group for x in t[i]}, key=lambda x: (x.bit_count(), x))

        def cover(mask):
            stats["cover_nodes"] += 1
            if stats["cover_nodes"] > 100000:
                raise OverflowError("cover budget")
            request = next((x for x in cells if not x & mask), None)
            if request is None:
                return mask
            for bit in bits(request):
                if all((s & (mask | bit)).bit_count() <= capacity for s in primary[i]):
                    answer = cover(mask | bit)
                    if answer:
                        return answer

        mask = cover(0)
        if not mask:
            return None
        assert all(mask & s for s in cells)
        assert all((mask & s).bit_count() <= capacity for s in primary[i])
        result[i] = donors, mask
    return result


def prefix(low, high, stats):
    proven = {}
    for x in sorted(set(low) | set(high), key=lambda p: (-size(p), p)):
        forced = sum(w for t, w in low.items() if finer(t, x))
        if not forced or size(x) < 967680:
            continue
        targets = [t for t in high if size(t) <= size(x)]
        missed = sum(w for t, w in high.items() if t not in targets)
        if missed < forced and lift(x, targets, stats) is not None:
            for k in range(missed, forced):
                assert proven.setdefault(k, size(x)) == size(x)
    assert set(range(21)) <= proven.keys()
    return [proven[k] for k in range(21)]


def replace(p, i, col):
    return p[:i] + (col,) + p[i+1:]


def structure(files, ids, rows, low, high, stats):
    """Prove the conditional partitions, and separate exceptional roots."""
    common, weight = Counter(low.values()).most_common(1)[0]
    assert weight == 2267 and size(common) == 120960 and len(common) == 16
    assert common[3] == (127,) and common[14] == (3, 12)
    assert common[5] == common[6] == (63,) and common[9] == (15,)
    qa = b"qa_queue_strict_partial_accept_and_clean_"
    gates = [(ids[qa + b"batch"], 3, 32, (2, 4, 8, 16, 32, 65)),
             (ids[qa + b"land"], 3, 95, (32, 95)),
             (ids[b"layer_attr"], 14, 3, (3, 12))]
    assert {n for n in rows if low[n] != high[n]} == {n for n, *_ in gates}
    variable = [p for p in files if len(files[p]) > 1]
    for n, i, absent, col in gates:
        path = variable[i]
        assert list(rows[n]) == [path]
        options = rows[n][path]
        assert classes(bag for bag, _ in options) == col
        assert sum(1 << j for j, (bag, _) in enumerate(options) if not bag) == absent
        assert high[n] == replace(common, i, col)
        for j, (bag, edges) in enumerate(options):
            if not bag:
                assert not edges
                continue
            clamped = next(profiles(files, rows, stats, (path, j)))
            assert clamped[n] == replace(common, i, (sum(col),))
    exact = Counter(low[n] for n in rows if low[n] == high[n])
    core = Counter({p: w for p, w in exact.items() if finer(p, common)})
    assert sum(core.values()) == 2334 and core[common] == 2267
    del core[common]
    binary = {}
    for p, w in (exact - core).items():
        if p == common or size(p) == 1:
            continue
        i, = [j for j, col in enumerate(p) if len(col) > 1]
        assert size(p) == 2 and w == 1 and i not in binary
        assert i == 9 or refines(common[i], p[i])
        binary[i] = p[i]
    assert set(binary) == {9, 11, 12, 14, 15} and binary[14] == common[14]
    assert sum(w for t, w in exact.items() if size(t) == 1) == 489
    return common, core


def types(common, core):
    """Merge blocks only when every strict refinement is constant inside."""
    groups = []
    for i, col in enumerate(common):
        split, flat = [], []
        for block in col:
            if any(sum(bool(x & block) for x in t[i]) > 1 for t in core):
                split.append((block, 1))
            else:
                flat.append(block)
        if flat:
            split.append((flat[0], len(flat)))
        groups.append(split)
    for row in product(*groups):
        yield tuple(x for x, _ in row), prod(w for _, w in row)


def loss(clauses, query, pool):
    return sum(w for col, w in clauses if not any(s & query and s & pool for s in col))


def worst(clauses, block, pool):
    return max(loss(clauses, x, pool) for x in bits(block))


def challenge(clauses, n, minimum, stats):
    """Can a query force all coupled misses AND at least the unary minima?"""
    for row in combinations_with_replacement(bits(63), n):
        stats["multisets"] += 1
        pool = sum(set(row))
        if not any(sum(bool(x & group) for x in row) < 4 and
                   worst(clauses, group, pool) >= minimum
                   for group in (4, 59)):
            return False
    return True


def budgets(cell, core, stats):
    unary = defaultdict(list)
    joint = 0
    for t, w in core.items():
        scope = [i for i, c in enumerate(cell) if sum(bool(s & c) for s in t[i]) > 1]
        if len(scope) == 1:
            i, = scope
            unary[i].append((t[i], w))
        if len(scope) > 1:
            assert refines(t[5], (4, 59)) and t[6] == (2, 4, 8, 49)
            joint += w
    assert joint == 21 and 9 not in unary
    assert unary[6] == [((2, 61), 1)] and unary[3] == [((63, 64), 1)]
    # Exactly one QA root is active. Its class within this cell is one
    # of these six values. Grant both inactive answers for the lower bound.
    unary[3].append(((2, 4, 8, 16, 32, 65), 1))
    bounds = []
    for n in range(1, 9):
        costs = {}
        for i, clauses in unary.items():
            pools = combinations(bits(cell[i]), min(n, cell[i].bit_count()))
            costs[i] = min(worst(clauses, cell[i], sum(pool)) for pool in pools)
        mask = 1 if n == 1 else 33 if n < 6 else 126
        assert mask.bit_count() <= n and worst(unary[3], 127, mask) == costs[3]
        if n == 1:
            assert worst(unary[3], 127, 32) <= costs[3] + 1
        if n <= 7:
            assert challenge(unary[5], n, costs[5], stats)
            assert costs[6] == int(n == 1)
        bounds.append(joint + sum(costs.values()))
    return tuple(bounds)


def curve(files, ids, rows, stats):
    # Observing all roots jointly recovers the complete path-local bag vector.
    joint = 1
    for path, options in files.items():
        columns = [table[path] for table in rows.values() if path in table]
        joint *= len(classes(tuple(col[i][0] for col in columns) for i in range(len(options))))
    stats["common_anchor_zero"] = joint
    low, high = profiles(files, rows, stats)
    common, core = structure(files, ids, rows, low, high, stats)
    stats["over_cell_budget"] = sum(size(t) > size(common) for t in low.values())
    result = prefix(Counter(low.values()), Counter(high.values()), stats)
    hist = Counter()
    for cell, multiplicity in types(common, core):
        hist[budgets(cell, core, stats)] += multiplicity
        stats["cell_types"] += 1
    total = size(common)
    assert sum(hist.values()) == total
    for k in range(21, 50):
        count = sum(w * next(i for i, cost in enumerate(costs, 1) if cost <= k)
                    for costs, w in hist.items())
        # If every cell uses one row, supply QA index 5 in a slack cell.
        assert count > total or min(c[0] for c in hist) < k
        result.append(count)
    assert result[-1] == total
    # Every cell necessary through 2334. Then the layer-active half plus
    # one absent reply, then two opposite rows, then any single row.
    result.extend([total] * (2335 - len(result)))
    result.extend([total // 2 + 1] + [2] * 6 + [1] * (len(rows) - 2341))
    assert len(result) == len(rows) + 1 == 2832
    assert result == sorted(result, reverse=True)
    return result


def main():
    if not __debug__:
        raise RuntimeError("this verifier requires Python assertions")
    stats = Counter()
    files = projections(json.loads((HERE / "dispatch021.json").read_bytes()))
    assert len(files) == 195 and sum(map(len, files.values())) == 282
    assert prod(map(len, files.values())) == 2028876595200
    ids, rows = observe(files, stats)
    values = curve(files, ids, rows, stats)
    breaks = [[k, x] for k, x in enumerate(values) if not k or x != values[k-1]]
    print(json.dumps(dict(product=PRODUCT, roots=len(ids), breakpoints=breaks, stats=stats),
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
