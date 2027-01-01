"""F01, deterministic exact integer and rational checks. Python 3.13 -B."""
from fractions import Fraction
from itertools import combinations
from math import comb


def ball(items, d):
    for k in range(d + 1):
        for parts in combinations(items, k):
            yield sum(parts)


def design(n, d, r):
    if not d:
        return [{0: 1} for _ in range(n)]
    width = r // d
    blocks = [(1 << min(n, j + width)) - (1 << j) for j in range(0, n, width)]
    b = len(blocks)
    assert b > d
    outputs = [{} for _ in range(n)]
    for k in range(d + 1):
        c = (-1)**(d-k) * comb(b-k-1, d-k)
        for union in ball_exact(blocks, k):
            for i, row in enumerate(outputs):
                point = union & ~(1 << i)
                row[point] = row.get(point, 0) + c
    return [{p: w for p, w in row.items() if w} for row in outputs]


def ball_exact(blocks, k):
    return map(sum, combinations(blocks, k))


def rank(rows):
    pivots = {}
    for row in rows:
        v = list(map(Fraction, row))
        while any(v):
            j = next(i for i, a in enumerate(v) if a)
            if j not in pivots:
                pivots[j] = [a / v[j] for a in v]
                break
            v = [a - v[j]*b for a, b in zip(v, pivots[j])]
    return len(pivots)


def run():
    calls = cases = checks = ranks = 0
    for n in range(3, 11):
        bits = [1 << i for i in range(n)]
        targets = [sum(bits) ^ bit for bit in bits]
        for d in range(min(n-2, 3) + 1):
            cols = list(ball(bits, d))
            def matrix(points):
                return [[(p & t) == t for t in cols] for p in points]
            for r in range(d, n-1):
                rows = design(n, d, r)
                used = sorted(set().union(*rows))
                assert all(p.bit_count() <= r for p in used)
                for t in cols:
                    y = {p: int(p & t == t) for p in used}
                    calls += len(y)
                    for x, row in zip(targets, rows):
                        assert sum(w*y[p] for p, w in row.items()) == int(x & t == t)
                        checks += 1
                if d:
                    assert len(used)*comb(r, d-1) >= (n-d+2)*comb(n, d-1)
                if d == r:
                    assert used == sorted(cols)
                    hidden = sum(bits[:d+1])
                    assert not any(p & hidden == hidden for p in used)
                    assert any(p & hidden == hidden for p in targets)
                if n == 6 and d == 2:
                    print('n,d,r', n,d,r, 'used', len(used), 'legal', sum(comb(n,k) for k in range(r+1)))
                    q = matrix(used)
                    goal = matrix(targets)
                    assert rank(q) == rank(q+goal)
                    ranks += 2
                    if d == r:
                        for i in range(len(q)):
                            subset = q[:i]+q[i+1:]
                            assert rank(subset+goal) > rank(subset)
                            ranks += 2
                cases += 1
    n = 6
    cols = list(ball([1 << j for j in range(n)], 2))
    targets = [63 ^ (1 << j) for j in range(n)]
    for label, pts, possible in [('small',cols[:7],False),
                                 ('layer',[x for x in range(64) if x.bit_count()==3],False),
                                 ('full',list(range(64)),True),
                                 ('direct',targets,True)]:
        pair = rank(matrix(pts)), rank(matrix(pts+targets))
        ranks += 2
        assert (pair[0] == pair[1]) == possible
        print(label, pair)
    print('cases',cases,'scalar calls',calls,'target checks',checks,'ranks',ranks)
    assert calls < 2_000_000 and ranks < 200


if __name__ == '__main__':
    run()
