"""Minimum transitive impact of controlling up to k jobs by added edges."""
from consider import generators
from flexible import extend
from progress import _bits
from residuals import upsets
from roles import make


def refine(base, targets, k, limit=100000):
    """Each target is a maximal accepted order extending base."""
    if k < 0:
        raise ValueError("negative endpoint budget")
    up = upsets(base)
    original = sum(x.bit_count() for x in base)
    best = None
    calls = 0

    def search(q, chosen, rows, edges):
        nonlocal best, calls
        if calls >= limit:
            raise OverflowError("proxy budget")
        calls += 1
        if best is not None and sum(x.bit_count() for x in q)-original >= best.added:
            return
        remaining = best.added+original-sum(x.bit_count() for x in q) if best else None
        active = []
        forced = []
        domains = []
        for x, y, candidates in rows:
            options = []
            left = right = 0
            for a, b in candidates:
                if q[a] >> b & 1:
                    continue
                if chosen >> a & chosen >> b & q[b] >> a & 1:
                    forced.append((a, b))
                    break
                if (chosen | (1 << a) | (1 << b)).bit_count() <= k:
                    if remaining is not None and not q[b] >> a & 1:
                        extra = 0
                        bit = 1 << b
                        for v in q:
                            if v & bit:
                                extra += (q[a] & ~v).bit_count()
                                if extra >= remaining:
                                    break
                        if extra >= remaining:
                            continue
                    options.append((a, b))
                    left |= 1 << a
                    right |= 1 << b
            else:
                if not options:
                    return
                domains.extend((left, right))
                active.append((x, y, options))
        edges = edges+forced
        if not active:
            best = make(base, q, edges)
            return
        bound = chosen.bit_count()
        packed = chosen
        for mask in sorted(domains, key=int.bit_count):
            if not packed & mask:
                bound += 1
                packed |= mask
        if bound > k:
            return

        # Replace all remaining occurrences of a one-sided proxy together.
        lefts = rights = 0
        for i in range(len(active)):
            lefts |= domains[2*i]
            rights |= domains[2*i+1]
        discard = 0
        for a in _bits((lefts ^ rights) & ~chosen):
            left = (lefts >> a) & 1
            candidates = (base[a] if left else up[a]) ^ (1 << a)
            for i, (x, y, _) in enumerate(active):
                if domains[2*i+1-left] >> a & 1:
                    candidates &= up[x] if left else base[y]
            if candidates:
                discard |= 1 << a

        def useful(i):
            return [(a, b) for a, b in active[i][2] if not (discard >> a | discard >> b) & 1]

        options, idx = min(((useful(i), i) for i in range(len(active))),
                           key=lambda pair: len(pair[0]))
        rest = active[:idx]+active[idx+1:]
        def key(pair):
            a, b = pair
            new = ((1 << a) | (1 << b)) & ~chosen
            return (new.bit_count(), -sum(bool(new & m) for m in domains),
                    a != active[idx][0], b != active[idx][1], pair)
        for a, b in sorted(options, key=key):
            search(extend(q, a, b), chosen | (1 << a) | (1 << b), rest, edges+[(a,b)])

    try:
        for q in sorted(map(tuple, targets), key=lambda r: sum(x.bit_count() for x in r)):
            rows = []
            for x, y in generators(q):
                if not base[y] >> x & 1:
                    options = [(a, b) for a in _bits(up[x]) for b in _bits(base[y] & ~q[a])]
                    rows.append((x, y, options))
            search(q, 0, rows, [])
    except OverflowError:
        return best, calls, False
    return best, calls, True
