"""Independent DAG and integer checks. Run beside small.py."""
from itertools import product, combinations
from small import row, observe, threshold


def profiles(g, a, b):
    u, v = row(g, a), row(g, b)
    return [(u[i], v[i], i) for i in sorted(u.keys() & v.keys())]


def score(lines, p, q):
    return min(((p*u + q*v, i) for u, v, i in lines), default=None)


def sharp(d, live):
    # b=0, z=1, w=2, a=3. The first graph has a shortcut.
    interior = list(range(4, d+3))
    g = {0: interior[:1] if live else [], 1: [], 2: [0]+interior, 3: [2, 1]}
    for x, y in zip(interior, interior[1:]+[1]):
        g[x] = [y]
    assert max(k for i in g for k in row(g, i).values()) <= d
    return g


def run():
    cases = 0
    for d in range(2, 33):
        a, b = sharp(d, False), sharp(d, True)
        old, new = profiles(a, 3, 0), profiles(b, 3, 0)
        for p, q in product(range(1, d+2), repeat=2):
            assert score(old, p, q) == (2*p, 0)
            assert score(new, p, q) == min((2*p, 0), (p+d*q, 1))
            assert (score(old, p, q) != score(new, p, q)) == (p == d+1 and q == 1)
            cases += 1
        w = [3]*(d+1) + [0]
        assert observe(a, w)[1] == (2*d+2, 0)
        assert observe(b, w)[1] == (2*d+1, 1)
        assert threshold(a, w, 2*d+1)[1] == len(a)
        assert threshold(b, w, 2*d+1)[1] == 1
    print("D = 2..32, mixed count pairs", cases)
    checks = classes = 0
    edges = list(combinations(range(4), 2))
    for a, b in combinations(range(4), 2):
        seen = {}
        for mask in range(64):
            dag = {x: [] for x in range(4)}
            for i, (y, x) in enumerate(edges):
                if mask >> i & 1:
                    dag[x].append(y)
            lines = profiles(dag, a, b)
            small = tuple(score(lines, p, q) for p, q in product(range(1, 5), repeat=2))
            big = tuple(observe(dag, [a]*p+[b]*q)[1] for p, q in product(range(1, 11), repeat=2))
            assert seen.setdefault(small, big) == big
            assert {i[1] for i in small if i} == {i[1] for i in big if i}
            checks += len(big)
        classes += len(seen)
    print("64 DAGs, six interfaces, mixed words", checks, "classes summed", classes)


if __name__ == "__main__":
    run()
