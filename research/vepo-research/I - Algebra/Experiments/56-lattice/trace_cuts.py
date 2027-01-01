"""Find exact independent cuts by implications on matching occurrences."""

from bisect import bisect_right
from collections import Counter
from itertools import product
from math import prod

from trace_plan import TracePlan, _advance


def _index(words):
    rows = []
    for word in words:
        row = {}
        for i, x in enumerate(word, 1):
            row.setdefault(x, []).append(i)
        rows.append(row)
    return rows


def _matches(words, rows, limit):
    # Strictly increasing along each coordinate. Within a first-coordinate
    # tie visit the other positions in decreasing lexicographic order.
    result = []
    for i, x in enumerate(words[0], 1):
        hits = [row.get(x, ()) for row in rows[1:]]
        if not all(hits):
            continue
        if prod(map(len, hits)) > limit - len(result):
            raise OverflowError('match limit exceeded')
        result.extend((i,) + tail for tail in product(*map(reversed, hits)))
    return result


def _below(i):
    while i:
        yield i
        i -= i & -i


def _above(i, n):
    while i <= n:
        yield i
        i += i & -i


def _sweep(words, rows, matches, work, budget):
    """For each match, maximize each greedy finish and longest chain separately."""
    sizes = tuple(map(len, words))
    tree = {}
    zero = (0,) * len(rows)
    ends = []
    parent = []
    best = (0, -1)
    for u in matches:
        prior = zero
        prev = (0, -1)
        for key in product(*(_below(i - 1) for i in u[1:])):
            budget[0] -= 1
            if budget[0] < 0:
                raise OverflowError('dominance probe limit exceeded')
            work['queries'] += 1
            if key in tree:
                v, chain = tree[key]
                prior = tuple(map(max, prior, v))
                prev = max(prev, chain)
        x = words[0][u[0] - 1]
        v = tuple(row[x][bisect_right(row[x], p)] for p, row in zip(prior, rows))
        work['searches_sparse'] += len(rows)
        chain = (prev[0] + 1, len(ends))
        best = max(best, chain)
        ends.append(v)
        parent.append(prev[1])
        for key in product(*(_above(i, n) for i, n in zip(u[1:], sizes[1:]))):
            budget[0] -= 1
            if budget[0] < 0:
                raise OverflowError('dominance probe limit exceeded')
            work['updates'] += 1
            if key in tree:
                other, longest = tree[key]
                tree[key] = tuple(map(max, v, other)), max(chain, longest)
            else:
                tree[key] = v, chain
    path = []
    i = best[1]
    while i >= 0:
        path.append(words[0][matches[i][0] - 1])
        i = parent[i]
    return ends, path[::-1]


def _rules(words, work, max_matches, max_probes):
    rows = _index(words)
    matches = _matches(words, rows, max_matches)
    work['matches'] += len(matches)
    budget = [max_probes]
    left, longest = _sweep(words, rows, matches, work, budget)
    rev = [w[::-1] for w in words]
    limits = [len(w) + 1 for w in words]
    mirrored = [tuple(n - x for n, x in zip(limits, u)) for u in reversed(matches)]
    right, _ = _sweep(rev, _index(rev), mirrored, work, budget)
    # A shared consequent per match avoids a quadratic set of edges.
    rules = [[[] for _ in range(n)] for n in limits]
    for v, r in zip(left, reversed(right)):
        for i, (n, p) in enumerate(zip(limits, r)):
            if n - p < v[i]:
                raise AssertionError('inconsistent greedy positions')
            rules[i][n - p].append(v)
            work['triggers'] += 1
    return rows, longest, rules


def _boundaries(rows, longest, rules, work):
    """Close greedy seeds incrementally. Retain only attained left heights."""
    seeds = [[0] for _ in rows]
    for x in longest:
        for line, row in zip(seeds, rows):
            line.append(row[x][bisect_right(row[x], line[-1])])
            work['searches_sparse'] += 1

    cut = [0] * len(rows)
    pending = []
    cuts = [tuple(cut)]
    ranks = [len(longest)]
    for p in range(1, len(longest) + 1):
        pending.append(tuple(line[p] for line in seeds))
        while pending:
            v = pending.pop()
            work['propagations'] += 1
            for i, bound in enumerate(v):
                while cut[i] < bound:
                    cut[i] += 1
                    work['positions'] += 1
                    pending.extend(rules[i][cut[i]])
        if p == len(longest) or any(a < line[p + 1] for a, line in zip(cut, seeds)):
            cuts.append(tuple(cut))
            ranks.append(len(longest) - p)
    return tuple(cuts), tuple(ranks)


def compile_sparse(traces, *, max_matches=200_000, max_probes=4_000_000, work=None):
    """Compile the same observer as trace_plan using sparse match tuples.

    Both bounds apply per call before pruning stage alternatives. Resource
    use also depends on input lengths and arity. Intended for few traces.
    """
    if type(max_matches) is not int or max_matches < 0:
        raise ValueError('max_matches must be a nonnegative integer')
    if type(max_probes) is not int or max_probes < 0:
        raise ValueError('max_probes must be a nonnegative integer')
    if work is None:
        work = Counter()
    words = list(dict.fromkeys(map(tuple, traces)))
    if not words:
        raise ValueError('expected at least one trace')
    rows, longest, rules = _rules(words, work, max_matches, max_probes)
    cuts, ranks = _boundaries(rows, longest, rules, work)
    stages = []
    for a, b in zip(cuts, cuts[1:]):
        pieces = dict.fromkeys(w[l:r] for w, l, r in zip(words, a, b))
        minimal = []
        for word in sorted(pieces, key=len):
            if not any(_advance(word, v, 0) == len(v) for v in minimal):
                minimal.append(word)
        stages.append(tuple(minimal))
    return TracePlan(tuple(stages), ranks)
