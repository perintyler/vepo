"""Coverage certificates. See DICTIONARIES.md for the two matching bounds."""

from collections import deque
from functools import cache, reduce
from operator import xor

from guarded_reach import clamp, digit, labels, union
from products import bits


CONTROLS = (15, 23, 77, 95, 11, 125, 116, 99)
TRIPLE = (104, 121, 133)
M = sum(map(digit, TRIPLE))
F = digit(10) | digit(62)
B_NAMES = (b"run_cached_build", b"run_sdk", b"run_sdk_configured")
FIXED = sum(map(digit, (15, 23, 76, 77, 79, 81, 94, 95, 96, 99, 101, 105, 106,
                        107, 110, 111, 116, 120, 122, 125, 131, 132, 134, 135, 136, 148)))
ONES = sum(map(digit, (95, 99, 125, 131)))


def possible_reads(d, graph, masks, controls, donors):
    """One bit per control assignment. Relax guards outside the control set."""
    size = 1 << len(controls)
    all_cells = (1 << size) - 1
    guards = {t: sum(1 << j for j in range(size) if j >> i & 1)
              for i, t in enumerate(controls)}
    guards.update({-t: all_cells ^ v for t, v in guards.items()})
    reverse = [[] for _ in graph]
    for u, edges in enumerate(graph):
        d.charge(len(edges))
        for v, t in edges:
            reverse[v].append((u, guards.get(t, all_cells)))

    for b in bits(donors):
        live = [all_cells if m & b else 0 for m in masks]
        done = [0] * len(graph)
        work = deque(i for i, mask in enumerate(live) if mask)
        while work:
            u = work.popleft()
            change = live[u] ^ done[u]
            if not change:
                continue
            done[u] = live[u]
            d.charge(len(reverse[u]))
            for v, allowed in reverse[u]:
                if change & allowed & ~live[v]:
                    live[v] |= change & allowed
                    work.append(v)
        yield b, live


def independent(forms, requested, spare, stats):
    """Small binary matrices. Check surjectivity by enumerating their row span."""
    if requested.bit_count() > spare.bit_count():
        return False
    span = {0}
    for b in bits(requested):
        stats["span_steps"] += len(span)
        if stats["span_steps"] > 1_000_000:
            raise OverflowError("span budget")
        row = forms.get(b, 0) & spare
        if row in span:
            return False
        span.update([v ^ row for v in span])
    return True


def routes(d, ids, graph, masks, forms, special, stats):
    primary, reached = d.reveals(ids[b"main"], graph, masks)
    lower = d.moment(primary)
    always = sum(digit(i) for i, v in enumerate(primary, 1) if v == 1)
    assert all(b > 0 and not b & (b-1) and b.bit_length() <= d.n
               and v >= 0 and not v & ~always for b, v in forms.items())
    exceptions = d.exceptions(graph, masks, primary, reached)
    controls = CONTROLS if special else ()
    control_mask = sum(map(digit, controls))
    size = 1 << len(controls)
    all_cells = (1 << size) - 1
    offsets = 0
    if special:
        # Add x60 to fill 104 when observed. Also add x84 when x15=0.
        assert always & digit(15)
        zero15 = d.literal(-15)
        assert d.apply(zero15, primary[83]) == zero15
        offsets = digit(60) | digit(84) | digit(15) | d.supports[primary[59]]

    @cache
    def possible(t, normalize):
        if t <= 1:
            return t * all_cells
        j, lo, hi = d.nodes[t]
        if normalize and j == 79:
            return possible(hi, normalize)
        if j not in controls:
            return possible(lo, normalize) | possible(hi, normalize)
        pos = controls.index(j)
        test = sum(1 << k for k in range(size) if k >> pos & 1)
        return (test & possible(hi, normalize)) | (~test & possible(lo, normalize))

    @cache
    def full(e, spare):
        stats["rank_tests"] += 1
        if e & digit(104):
            spare &= ~offsets
        return independent(forms, e, spare, stats)

    active = {i: [0] * size for i, p in enumerate(exceptions) if p}
    stats["roots_with_exceptions"] = len(active)
    for b, col in possible_reads(d, graph, masks, controls, always & ~control_mask):
        for i, free in active.items():
            for s in bits(all_cells ^ col[i]):
                free[s.bit_length()-1] |= b

    failures = set()
    plans={}
    @cache
    def plan(e,spare,norm=False):
        if e & digit(104):spare &= ~offsets
        pivots={}
        for b in bits(e):
            x,y=forms[b]&spare,b
            while x:
                k=x&-x
                if k not in pivots:
                    pivots[k]=(x,y)
                    break
                u,v=pivots[k]
                x^=u
                y^=v
            else:raise AssertionError
        return norm,tuple((k,*pivots[k]) for k in reversed(sorted(pivots)))
    for i, free in active.items():
        p = exceptions[i]
        for k, spare in enumerate(free):
            e = sum(b for b, node in p.items() if possible(node, False) >> k & 1)
            if full(e, spare):
                if e:plans[i,k]=plan(e,spare)
                continue
            assert special
            if spare & digit(79):
                norm = sum(b for b, node in p.items() if possible(node, True) >> k & 1)
                if full(norm, spare & ~digit(79)):
                    plans[i,k]=plan(norm,spare&~digit(79),True)
                    continue
            # No normalization here. The actual triple stays fixed as F varies.
            assert e == M and not F & ~spare and not F & offsets
            assert all(full(M ^ b, F) and not d.supports[p[b]] & F for b in bits(M))
            cell = sum(digit(t) for j, t in enumerate(controls) if k >> j & 1)
            clash = d.cube(control_mask, cell)
            for b in bits(M):
                clash = d.apply(clash, p[b])
            guard = d.cube(FIXED | digit(133), ONES | digit(133))
            assert d.apply(clash, guard) == clash
            plans[i,k]=None
            failures.add(i)
            stats["exceptional_cells"] += 1
    extra = 0
    if special:
        assert failures == {ids[name] for name in B_NAMES}
        extra = 2 * matching_cells(d, ids, graph, masks, forms)
    return lower, extra, plans, exceptions, plan


def matching_cells(d, ids, graph, masks, forms):
    """A lower bound by disjoint cells and the matching two-row repair."""
    assert FIXED & digit(15) and not ONES & digit(15)
    assert not FIXED & (M | F)
    base = ((1 << d.n) - 1) & ~(M | F)
    shared = None
    for flag in (0, 1):
        restricted = clamp(d, graph, FIXED | digit(133), ONES | flag * digit(133))
        a, _ = d.reveals(ids[b"main"], restricted, masks)
        sides = [d.reveals(ids[name], restricted, masks)[0] for name in B_NAMES]
        b = sides[0]
        assert all(row == b for row in sides)
        assert all(not d.supports[v] & (M | F | FIXED) for v in a + b)
        for j in labels(M | F):
            assert a[j-1] == int(bool(F & digit(j)))
            assert b[j-1] == int(j in TRIPLE and (j != 121 or flag == 1))
        pair = [v[i-1] for v in (a, b) for i in labels(base)]
        if shared is not None:
            assert shared == pair
        shared = pair

    assert all(a[i-1] == 1 for i in labels(FIXED | digit(60) | digit(84)))
    linear = reduce(xor, (forms.get(b, 0) for b in bits(M)))
    parity = linear ^ digit(60) ^ digit(84)
    assert not parity & ~base
    assert all(a[i-1] == 1 for i in labels(parity))
    equal = 1
    for j in labels(base):
        x, y = a[j-1], b[j-1]
        assert d.apply(x, y) == y
        if x != y:
            assert x == 1 and parity & digit(j)
            equal = d.apply(equal, y)
    return d.moment([a[j-1] for j in labels(base)], equal, FIXED.bit_count())
