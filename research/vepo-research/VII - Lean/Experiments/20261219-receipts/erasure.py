"""Small literal transcript oracle, including falsifying controls."""
from itertools import product, combinations


def replies(paths, queries, lost, values):
    return tuple(None if lost & q else tuple((x, values[x]) for x in paths if x in q)
                 for q in queries)


def exact(paths, keys, queries, losses):
    seen = {}
    for lost in losses:
        for v in product([0, 1], repeat=max(keys)+1):
            values = [v[k] for k in keys]
            obs = replies(paths, queries, lost, values)
            target = tuple(None if i in lost else values[i] for i in paths)
            if seen.setdefault(obs, target) != target:
                return False
    return True


def law(paths, keys, queries, losses):
    codes = set()
    for lost in losses:
        good = tuple(j for j, q in enumerate(queries) if not lost & q)
        if good in codes:
            return False
        codes.add(good)
        available = {keys[x] for j in good for x in queries[j]}
        if not {keys[x] for x in paths if x not in lost} <= available:
            return False
    return True


def run():
    paths = range(3)
    tests = [set(c) for k in range(4) for c in combinations(paths, k)]
    tally = 0
    for keys in [(0, 1, 2), (0, 0, 1), (0, 1, 0), (0, 1, 1), (0, 0, 0)]:
        for queries in product(tests, repeat=2):
            for bits in range(256):
                losses = [s for j, s in enumerate(tests) if bits >> j & 1]
                assert law(paths, keys, queries, losses) == exact(paths, keys, queries, losses)
                tally += 1
    print("three-path fixed contracts", tally)
    for n in [2, 3, 4]:
        paths = range(2**n-2)
        keys = [min(x, len(paths)-1-x) for x in paths]
        queries = [{x for x in paths if (x+1) >> i & 1} for i in range(n)]
        losses = [set()] + [{x} for x in paths]
        assert exact(paths, keys, queries, losses)
        if n >= 3:
            assert not exact(paths, list(paths), queries, losses)
            assert not exact(paths, keys, queries, losses + [{0, 1}])
        print(n, "tests", len(paths), "paths", len(set(keys)), "independent labels")
    # Two suppressed tests cannot recover a transient event in the other batch.
    assert replies([0, 1], [{0, 1}], {0}, [0, 0]) == replies([0, 1], [{0, 1}], {0}, [0, 1])
    # Same later success, either earlier failure or earlier success.
    assert replies([0], [{0}], {0}, [0]) != replies([0], [{0}], set(), [0])


if __name__ == "__main__":
    run()
