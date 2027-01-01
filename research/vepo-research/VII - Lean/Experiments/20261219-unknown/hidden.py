"""Compare component transfer to a literal transcript oracle."""
from itertools import combinations, product
from cuts import locate


def subsets(items):
    for size in range(len(items)+1):
        yield from map(frozenset, combinations(items, size))


def graph(allowed, tests, failures, paths):
    signatures = set()
    for f in failures:
        clear = tuple(i for i, t in enumerate(tests) if not t & f)
        if clear in signatures:
            return False
        signatures.add(clear)
        seen = set().union(*(t for t in tests if not t & f))
        for a, b in product(allowed, repeat=2):
            components = list(range(6))
            for x in seen:
                u, v = components[a[x]], components[3+b[x]]
                components = [u if i == v else i for i in components]
            if any(components[a[x]] != components[3+b[x]] for x in paths if x not in f):
                return False
    return True


def literal(allowed, tests, failures, paths):
    answers = {}
    for a, f in product(allowed, failures):
        for bits in product(range(2), repeat=max(a)+1):
            target = tuple(None if x in f else bits[a[x]] for x in paths)
            reply = tuple(None if t & f else tuple(target[x] for x in sorted(t)) for t in tests)
            if answers.setdefault(reply, target) != target:
                return False
    return True


def main():
    paths = range(3)
    maps = [(0, 0, 0), (0, 1, 1), (0, 1, 0), (0, 0, 1), (0, 1, 2)]
    empty = frozenset()
    single = [empty] + [frozenset([x]) for x in paths]
    tests = [frozenset([0, 2])]
    for k in [maps[1], maps[3]]:
        assert graph([k], tests, [empty], paths)
    assert not graph([maps[1], maps[3]], tests, [empty], paths)
    total = valid = 0
    for allowed in subsets(maps):
        if not allowed:
            continue
        for tests in subsets(list(subsets(paths))):
            for failures in ([empty], single):
                ok = graph(allowed, tests, failures, paths)
                assert ok == literal(allowed, tests, failures, paths)
                total += 1
                valid += ok
    print("fixed families", total, "recoverable", valid)
    for n in range(1, 65):
        rows = set()
        for i, b in product(range(n), range(2)):
            target = [b if j <= i else 1-b for j in range(n)]
            out, log = locate(n, target.__getitem__)
            assert out == target and len(log) == (2*n-1).bit_length()
            rows.add(tuple(out))
        assert len(rows) == 2*n
        for j in range(n):
            assert len({r[:j]+r[j+1:] for r in rows}) < 2*n
    print("cut widths 1..64, all adaptive paths and single omissions passed")
    # Remove the structural promise. An unqueried site changes without notice.
    out, queries = locate(6, lambda _: 0)
    other = out.copy()
    other[next(i for i in range(6) if i not in queries)] = 1
    assert locate(6, other.__getitem__)[0] != other


if __name__ == "__main__":
    main()
