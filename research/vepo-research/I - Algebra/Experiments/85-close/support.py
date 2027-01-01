"""Lower bounds on the disagreement density of two linked word plans."""

from bisect import bisect_right
from collections import Counter, defaultdict


def _trace(plan):
    names = []
    changes = Counter()
    moving = set()
    for g in plan:
        if len(g) == 1:
            continue
        name, a, b = g
        a, b = tuple(a), tuple(b)
        if a != b:
            names.append(name)
            changes[name] += len(b) - len(a)
            if len(a) != len(b):
                moving.add(name)
    return names, changes, moving


def _runs(sequence):
    runs = []
    for i in sequence:
        if not runs or runs[-1] != i:
            runs.append(i)
    if len(runs) > 1 and runs[0] == runs[-1]:
        runs.pop()
    return runs


def _alternates(a, b):
    # Test for a b a b after making a the earlier list.
    if a[0] > b[0]:
        a, b = b, a
    j = bisect_right(a, b[0])
    return j < len(a) and a[j] < b[-1]


def _cyclic_masks(word, k):
    # Worst endpoint among greedy embeddings of permutations of each
    # subset. Endpoint after a fixed next name is monotone in the cursor.
    n = len(word)
    pos = [[] for _ in range(k)]
    for i, v in enumerate(word * 2):
        pos[v].append(i)
    valid = [True] * (1 << k)
    for start in range(n):
        end = [start - 1] * len(valid)
        for mask in range(1, len(valid)):
            if not valid[mask]:
                continue
            bits = mask
            while bits:
                last = bits & -bits
                bits -= last
                sub = mask ^ last
                if not valid[sub]:
                    valid[mask] = False
                    break
                places = pos[last.bit_length() - 1]
                j = bisect_right(places, end[sub])
                if j == len(places) or places[j] >= start + n:
                    valid[mask] = False
                    break
                end[mask] = max(end[mask], places[j])
    return valid


def support_bound(first, second, *, max_pairs=100_000, max_states=500_000,
                  work=None):
    """Return h. If outputs differ, at least 2**(-h) of assignments differ.

    Also, from any reference assignment there is a witness within h
    flips if there is any witness. Limits skip optional refinements.
    Arbitrary repetitions, arbitrary hashable names, exact final words.
    """
    if any(type(x) is not int or x < 0 for x in (max_pairs, max_states)):
        raise ValueError('invalid refinement limits')
    if work is None:
        work = Counter()
    p, a, move_p = _trace(first)
    q, b, move_q = _trace(second)
    if not p and not q:
        return 0
    # Two or more exceptional coordinates require equal length slopes.
    word = _runs(i for i in p + q[::-1] if a[i] == b[i])
    positions = defaultdict(list)
    for t, i in enumerate(word):
        positions[i].append(t)
    k = len(positions)
    moving = move_p | move_q
    cap = min(k, 1 + sum(i in moving for i in positions))
    total = 0
    h = 1
    for n, count in enumerate(sorted(map(len, positions.values()), reverse=True), 1):
        total += count
        if n <= cap and total >= n * (n + 1) // 2 + 1:
            h = n
    # Cyclic gap inequality and the strict case for five names.
    max_count = max(map(len, positions.values()), default=0)
    h = min(h, 3 if max_count == 3 else max(2, 2 * max_count - 4))
    if h <= 1:
        return 1
    if k * (k - 1) // 2 <= max_pairs:
        colors = {}
        for i in positions:
            forbidden = {c for j, c in colors.items()
                         if _alternates(positions[i], positions[j])}
            color = 0
            while color in forbidden:
                color += 1
            colors[i] = color
        work['pairs'] += k * (k - 1) // 2
        h = min(h, max(colors.values()) + 1)
    if h > 1 and k < max_states.bit_length() and len(word) * (1 << k) <= max_states:
        ix = {v: i for i, v in enumerate(positions)}
        valid = _cyclic_masks([ix[v] for v in word], k)
        work['states'] += len(word) * len(valid)
        fixed = sum(1 << i for v, i in ix.items() if v not in moving)
        h = min(h, max(m.bit_count() for m, ok in enumerate(valid)
                       if ok and (fixed & m).bit_count() <= 1))
    return h
