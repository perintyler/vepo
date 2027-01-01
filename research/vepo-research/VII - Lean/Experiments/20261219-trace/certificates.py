"""Small certificates, paths and coupled domains by direct enumeration."""
from itertools import product


def run(a):
    i = a[0] % 2
    j = 1 + i
    return [(0, 2, i), (j, 3, a[j] % 3), (0, 5, a[0] % 5)]


def replay():
    inputs = list(product(range(4), repeat=3))
    for a in inputs:
        for b in inputs:
            expected = all(b[i] % m == ans for i, m, ans in run(a))
            assert expected == (run(a) == run(b))
    assert run((0, 1, 2))[:2] == run((2, 1, 2))[:2]
    assert run((0, 1, 2)) != run((2, 1, 2))
    print(len(inputs)**2, "trace pairs")


def subsets(items):
    for bits in product(range(2), repeat=len(items)):
        yield frozenset(i for i, b in zip(items, bits) if b)


def certificates():
    rows = list(product(range(2), repeat=3))
    sites = list(subsets(range(3)))
    total = absent = replaceable = 0
    for domain in subsets(rows):
        for a in domain:
            alternatives = {b: frozenset(i for i in range(3) if a[i] != b[i]) for b in domain}
            replace = all(all(a[:i]+(b[i],)+a[i+1:] in domain for i in range(3)) for b in domain)
            replaceable += replace
            every = True
            for obs in [run, *(lambda b, i=i: b[i] for i in range(3))]:
                bad = {b for b in domain if obs(a) != obs(b)}
                cert = [s for s in sites if all(obs(a) == obs(b) for b in domain
                                                if all(a[i] == b[i] for i in s))]
                assert set(cert) == {s for s in sites if all(s & alternatives[b] for b in bad)}
                forced = frozenset.intersection(*cert)
                assert forced == frozenset(i for b in bad if len(alternatives[b]) == 1
                                           for i in alternatives[b])
                least = any(all(s <= t for t in cert) for s in cert)
                assert least == (forced in cert)
                every &= least
                total += 1
                absent += not least
            assert replace == every
    print(total, "anchor/observer cases", absent, "without least set", replaceable,
          "replaceable anchors")


if __name__ == "__main__":
    replay()
    certificates()
