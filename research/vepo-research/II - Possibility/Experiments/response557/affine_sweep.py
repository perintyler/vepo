"""Lower envelopes for weighted Boolean mismatches with a feasibility oracle.

A piece is (intercept, slope, witness mask, possible variation mask).
A forbidden row (scope, pattern) excludes every z with z & scope == pattern.
All slopes per mismatch are positive. The all-zero mask must be feasible.
"""

from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache

from migration_check import require


def envelope(lines):
    """Keep positive-length pieces on the nonnegative half-line."""
    best = {}
    for a, b, z, m in lines:
        if b not in best or a < best[b][0]:
            best[b] = (a, z, m)
        elif a == best[b][0]:
            _, y, n = best[b]
            best[b] = (a, min(y, z), m | n | (y ^ z))
    starts = []
    pieces = []
    for b in sorted(best, reverse=True):
        a, z, m = best[b]
        while pieces:
            c, d, y, _ = pieces[-1]
            t = Fraction(a - c, d - b)
            if t > starts[-1]:
                break
            starts.pop()
            pieces.pop()
        starts.append(t if pieces else Fraction(0))
        pieces.append((a, b, z, m))
    return (starts, pieces)


def bits(m):
    while m:
        bit = m & -m
        yield (bit.bit_length() - 1)
        m -= bit


def merge(pieces, w):
    """Add independent envelopes by merging changes on disjoint bit sets."""
    events = defaultdict(list)
    for starts, lines in pieces:
        prev = (0, 0, 0, 0)
        for t, (a, b, z, m) in zip(starts, lines):
            events[t].append((a - prev[0], b - prev[1], z ^ prev[2], m ^ prev[3]))
            prev = (a, b, z, m)
            w.charge('merge_lines', 1)
    A = B = Z = M = 0
    starts = []
    lines = []
    for t, diffs in sorted(events.items()):
        for a, b, z, m in diffs:
            A += a
            B += b
            Z ^= z
            M ^= m
        starts.append(t)
        lines.append((A, B, Z, M))
    return (starts, lines)


def engine(cost, w, now):
    """Memoize solutions on the suffix starting at the last refinement."""

    @cache
    def solve(V, Q):
        w.charge('states', 1, 400000)
        starts, lines = compute(V, Q)
        if starts:
            # Earlier solves remain valid on this suffix. Never query backwards.
            i = bisect_right(starts, now[0]) - 1
            starts = [Fraction(0)] + starts[i + 1:]
            lines = lines[i:]
        w.charge('pieces', len(lines), 400000)
        return (starts, lines)

    def compute(V, Q):
        if Q and Q[0][0] == 0:
            return ([], [])
        if not V:
            return ([Fraction(0)], [(0, 0, 0, 0)])
        if V.bit_count() == 1 and (not Q):
            a, b = cost[V.bit_length() - 1]
            return envelope([(0, 0, 0, 0), (a, b, V, 0)])

        # An occurrence with pattern zero could forbid clearing this bit.
        positives = forced_one = forced_zero = 0
        for s, m in Q:
            positives |= s ^ m
            if s.bit_count() == 1:
                forced_one |= s ^ m
                forced_zero |= m
        # Otherwise a nonnegative mismatch can only get worse from here.
        forced_zero |= V & now[1] & ~positives
        if forced_zero & forced_one:
            return ([], [])
        clear = forced_zero | forced_one
        if clear:
            H = tuple(sorted({(s & ~clear, m & ~clear) for s, m in Q
                              if (s & forced_one) == (m & clear)}))
            starts, lines = solve(V & ~clear, H)
            if not forced_one:
                return (starts, lines)
            A = sum((cost[i][0] for i in bits(forced_one)))
            B = sum((cost[i][1] for i in bits(forced_one)))
            return (starts, [(u + A, v + B, z | forced_one, m) for u, v, z, m in lines])
        used = 0
        frequency = Counter()
        for s, m in Q:
            w.charge('degree', s.bit_count())
            used |= s
            frequency.update(bits(s))
        if V != used:
            rest = solve(used, Q)
            if not rest[0]:
                return ([], [])
            return merge([rest] + [solve(1 << i, ()) for i in bits(V ^ used)], w)

        # Branch assignments can disconnect a previously coupled block.
        groups = []
        remain = V
        while remain:
            U = remain & -remain
            last = 0
            while U != last:
                w.charge('connections', len(Q))
                last = U
                for s, m in Q:
                    if s & U:
                        U |= s
            remain ^= U
            groups.append(U)
        if len(groups) > 1:
            sets = [solve(U, tuple((s, m) for s, m in Q if s & U)) for U in groups]
            if any(not d for d, _ in sets):
                return ([], [])
            return merge(sets, w)

        k = min(frequency, key=lambda i: (-frequency[i], i))
        h = 1 << k
        a, b = cost[k]
        choices = []
        for z in [0, h]:
            R = tuple(sorted({(s & ~h, m & ~h) for s, m in Q if not s & h or m & h == z}))
            _, lines = solve(V ^ h, R)
            w.charge('options', len(lines))
            choices.extend(((u + a, v + b, y | h, m) if z else (u, v, y, m) for u, v, y, m in lines))
        return envelope(choices)

    return solve


def sweep(cost, oracle, w):
    """Ask for either a feasible model (dict) or a refuted subset of bit IDs."""
    require(all(type(a) is int and type(b) is int and b > 0 for a, b in cost))
    now = [Fraction(0), 0]
    solve = engine(cost, w, now)
    blocks = {}
    owner = {}
    for i, (a, b) in enumerate(cost):
        blocks[i] = ({i}, [], envelope([(0, 0, 0, 0), (a, b, 1 << i, 0)]))
        owner[i] = i
    t = Fraction(0)
    curve = []
    conflicts = []
    for iteration in range(10000):
        nxt = None
        A = B = Z = M = 0
        for V, Q, (starts, lines) in blocks.values():
            w.charge('parts', 1)
            k = bisect_right(starts, t) - 1
            a, b, z, m = lines[k]
            A += a
            B += b
            Z |= z
            M |= m
            if k + 1 < len(starts) and (nxt is None or starts[k + 1] < nxt):
                nxt = starts[k + 1]
        x = oracle(Z)
        if isinstance(x, dict):
            if curve:
                u, c, d, y, _ = curve[-1]
                require(t > u and A + B * t == c + d * t and (B <= d))
                # Any tied original line was already optimal on the first piece.
                if B == d:
                    if nxt is None:
                        require(B == Z == 0)
                        solve.cache_clear()
                        return curve, conflicts
                    t = nxt
                    continue
            w.charge('accepted', 1, 4096)
            curve.append((t, A, B, Z, M))
            if nxt is None:
                require(B == Z == 0)
                solve.cache_clear()
                return curve, conflicts
            t = nxt
        else:
            w.charge('learned', 1, 4096)
            require(x and all(0 <= i < len(cost) for i in x))
            mask = sum(1 << i for i in set(x))
            forbid = Z & mask
            require(forbid)
            conflicts.append((mask, forbid))
            V = set()
            Q = [(mask, forbid)]
            for k in sorted({owner[i] for i in x}):
                vs, qs, _ = blocks.pop(k)
                V.update(vs)
                Q.extend(qs)
            key = min(V)
            for i in V:
                owner[i] = key
            w['max'] = max(w['max'], len(V))
            now[0] = t
            now[1] = sum(1 << i for i, (a, b) in enumerate(cost)
                         if a * t.denominator + b * t.numerator >= 0)
            blocks[key] = (V, Q, solve(sum(1 << i for i in V), tuple(sorted(Q))))
    raise OverflowError('rounds')
