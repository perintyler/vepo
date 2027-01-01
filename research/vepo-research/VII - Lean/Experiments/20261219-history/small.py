"""Deterministic unit DAG checks. Parents point toward ancestors."""
from collections import Counter, deque
from itertools import product


def row(dag, node):
    d, q = {node: 0}, deque([node])
    while q:
        x = q.popleft()
        for y in dag[x]:
            if y not in d:
                d[y] = d[x] + 1
                q.append(y)
    return d


def observe(dag, word):
    d = {x: row(dag, x) for x in word}
    mx = tuple(x for x in d if all(x == y or x not in d[y] for y in d))

    def pick(xs):
        if len(xs) < 2:
            return None
        return min(((sum(d[x][c] for x in xs), c)
                    for c in set.intersection(*(set(d[x]) for x in xs))), default=None)

    return mx, pick(word), pick(mx)


def graph(profile):
    g = {x: [] for x in range(5)}
    for candidate, costs in enumerate([profile, (1, 5), (5, 1)]):
        for x, cost in zip([3, 4], costs):
            for _ in range(cost - 1):
                y = len(g)
                g[y] = []
                g[x].append(y)
                x = y
            g[x].append(candidate)
    return g


def threshold(g, w, s):
    b = len(g)
    new = {**g, b: []}
    for j in range(1, s + 1):
        new[b+j] = [b+j-1]
    head = b+s+1
    new[head] = [w[0], b+s]
    for x in set(w[1:]):
        new[head+1+x] = [x, b]
    out = observe(new, [head] + [head+1+x for x in w[1:]])[1]
    score, old = observe(g, w)[1]
    assert out == (len(w) + min(score, s), old if score <= s else b)
    return out


def run():
    graphs = [graph(p) for p in [(3, 3), (2, 4), (4, 4)]]
    freq = [Counter() for _ in graphs]
    for x, y in product(range(1, 25), repeat=2):
        w = x * [3] + y * [4]
        a, b, bad = obs = [observe(g, w) for g in graphs]
        assert a == b
        assert (a[1] != bad[1]) == (x == y)
        for counts, (_, result, _) in zip(freq, obs):
            counts[result[1]] += 1
    print("576 mixed pairs", freq)
    for g in graphs:
        assert observe(g, []) == ((), None, None)
        assert observe(g, [4]) == ((4,), None, None)
        assert observe(g, [4, 4]) == ((4,), (0, 4), None)
        assert observe(g, [4, 3, 4])[0] == (4, 3)
        for k in range(2, 6):
            for w in product([3, 4], repeat=k):
                m, _ = observe(g, w)[1]
                for s in {0, max(0, m-1), m, m+1}:
                    threshold(g, w, s)
    # Same winner and reach in the pure chain, shorter path to zero.
    slow = {0: [], 1: [0], 2: [1]}
    fast = {**slow, 2: [1, 0]}
    for g in [slow, fast]:
        assert observe(g, [2, 0])[1][1] == 0
    assert threshold(slow, [2, 0], 1)[1] == 3
    assert threshold(fast, [2, 0], 1)[1] == 0
    assert observe({**slow, 3: [1, 0]}, [2, 3])[1] == (2, 1)
    assert observe({**fast, 3: [1, 0]}, [2, 3])[1] == (2, 0)
    # A repeated pure input can reveal reach not tested by direct comparison alone.
    assert observe(slow, [2, 1, 1])[1][1] == 1
    assert observe({0: [], 1: []}, [0, 1]) == ((0, 1), None, None)
    print("arity, order, repetition, threshold, shortcut and absence controls passed")


if __name__ == "__main__":
    run()
