"""F02 small exact specializations. Masks are little-endian sets."""
from itertools import combinations
from collections import Counter


def sets(bits, k):
    return [sum(c) for c in combinations(bits, k)]


def degrees():
    # All Boolean tables on four variables, filtered by exact Möbius transform.
    for table in range(65536):
        c = [(table >> x) & 1 for x in range(16)]
        for i in [1, 2, 4, 8]:
            for x in range(16):
                if x & i:
                    c[x] -= c[x ^ i]
        if all(v == 0 or x.bit_count() <= 2 for x, v in enumerate(c)):
            yield table


def check(f, bits, r, stages):
    b = r // 2
    blocks = [sum(bits[i:i+b]) for i in range(0, len(bits), b)]
    calls, y = [], {}
    def ask(masks):
        new = set(masks) - y.keys()
        assert all(0 <= x <= sum(bits) and x.bit_count() <= r for x in new)
        calls.append(len(new))
        y.update((x, f(x)) for x in new)
    pairs = sets(bits, 2)
    if stages == 1:
        ask([0] + bits + pairs)
    elif stages == 2:
        ask([0] + bits + blocks + sets(blocks, 2))
        known = sum(i for i in bits if y[i] != y[0])
        selected = list(blocks)
        for a, c in combinations(blocks, 2):
            if (a+c) & known or y[a+c] - y[a] - y[c] + y[0]:
                selected.append(a+c)
        ask(x for x in pairs if any(x & z == x for z in selected))
    else:
        ask([0] + bits)
        known = sum(i for i in bits if y[i] != y[0])
        rest = [x & ~known for x in blocks if x & ~known]
        ask([x for x in pairs if x & known] + rest + sets(rest, 2))
        hits = [x for x in rest + sets(rest, 2) if y[x] != y[0]]
        z = min(hits, key=int.bit_count) if hits else 0
        ask(x for x in pairs if x & z == x)
    c = {0:y[0]}
    for x in bits:
        c[x] = y[x]-y[0]
    for x in pairs:
        c[x] = y[x] - sum(v for t, v in c.items() if x & t == t) if x in y else 0
    assert all(sum(v for t, v in c.items() if t & i == 0) == f(sum(bits)^i) for i in bits)
    return sum(calls)


def collisions():
    bits = [1 << i for i in range(6)]
    triples = sets(bits, 3)
    # Every first batch consisting of two distinct triples. At each pivot k,
    # count the second-batch incidence obligation over all selectors j.
    counts, checks = Counter(), 0
    for first in combinations(triples, 2):
        worst = 0
        for k in bits:
            total = 0
            for j in bits:
                if k == j:
                    continue
                group = [x for x in bits if x != j and
                         all(bool(u & x) == bool(u & k) for u in first if u & j)]
                outputs = set()
                for x in group:
                    def g(u):
                        return bool(u & (x if u & j else k))
                    assert all(g(u) == bool(u & k) for u in first)
                    outputs.add(tuple(g(63^i) for i in bits))
                    checks += 1
                assert len(outputs) == len(group)
                total += (len(group)-1).bit_length()
            worst = max(worst, (total + 2)//3)
        counts[worst] += 1
    print('first batches',sum(counts.values()),'class entries',checks,'second lower',sorted(counts.items()))


def linear():
    n, r = 8, 3
    bits = [1 << i for i in range(n)]
    blocks = [sum(bits[i:i+r]) for i in range(0,n,r)]
    count = 0
    for x in [0]+bits:
        for flip in (False, True):
            def f(mask):
                return bool(mask & x) ^ flip
            first = {u:f(u) for u in [0]+blocks}
            z = next((u for u in blocks if first[u] != first[0]),0)
            candidates = [u for u in bits if u & z]
            second = [sum(c for i,c in enumerate(candidates) if (i >> j) & 1)
                      for j in range(max(0,len(candidates)-1).bit_length())]
            assert all(u.bit_count() <= r for u in second)
            index = sum((f(u)^first[0]) << j for j,u in enumerate(second))
            assert (candidates[index] if z else 0) == x
            count += len(first)+len(second)
    print('degree 1',18,'calls',count)
    return count


def main():
    count = linear()
    tables = list(degrees())
    print('degree ≤2 four-variable tables',len(tables))
    bits = [1 << i for i in range(8)]
    for r in [2,4,6]:
        totals = [0,0,0]
        peak = [0,0,0]
        copies = 0
        for coords in [(0,1,2,3),(0,2,4,6),(1,3,4,7),(0,1,5,6)]:
            lookup = [sum(((x>>j)&1)<<i for i,j in enumerate(coords)) for x in range(256)]
            for table in tables:
                def f(x):
                    return (table >> lookup[x]) & 1
                for s in [1,2,3]:
                    used = check(f,bits,r,s)
                    totals[s-1] += used
                    peak[s-1] = max(peak[s-1],used)
                copies += 1
        count += sum(totals)
        print('radius',r,'embeddings',copies,'calls',totals,'max',peak)
    print('total design calls',count)
    assert count < 2_000_000
    collisions()


if __name__ == '__main__':
    main()
