"""Compare repeatable permutations at bounded observation width.

A generator p acts on a word x by output[i] = x[p[i]]. The empty history
is allowed. Alternatives may be applied repeatedly in arbitrary order.
"""
from collections import deque
from itertools import combinations
from typing import NamedTuple


class Witness(NamedTuple):
    word: tuple[int, ...]
    positions: tuple[int, ...]
    wanted: tuple[int, ...]
    side: int


def _shapes(total, parts, bound):
    if total == 0:
        yield ()
    elif parts:
        for i in range(min(total, bound), 0, -1):
            for rest in _shapes(total - i, parts - 1, i):
                yield (i, *rest)


def _configurations(points, sizes):
    if not sizes:
        yield ()
        return
    for block in combinations(sorted(points), sizes[0]):
        for tail in _configurations(points.difference(block), sizes[1:]):
            yield (block, *tail)


def _image(p, config):
    return tuple(tuple(sorted(p[i] for i in block)) for block in config)


def _validated(n, q, k, generators):
    if any(type(v) is not int for v in (n, q, k)) or n < 0 or q < 2 or k < 0:
        raise ValueError("invalid degree, alphabet or width")
    perms = tuple(tuple(p) for p in generators)
    for p in perms:
        if len(p) != n or any(type(i) is not int for i in p) or sorted(p) != list(range(n)):
            raise ValueError("expected a permutation of 0 through n-1")
    return perms


def _levels(n, q, k):
    for r in range(1, min(n, k) + 1):
        for shape in _shapes(r, q - 1, r):
            yield tuple(_configurations(set(range(n)), shape))


def _partition(points, generators):
    labels = {}
    for seed in points:
        if seed in labels:
            continue
        labels[seed] = seed
        queue = deque([seed])
        while queue:
            curr = queue.popleft()
            for p in generators:
                nxt = _image(p, curr)
                if nxt not in labels:
                    labels[nxt] = seed
                    queue.append(nxt)
    return labels


def distinguish(n, q, k, left, right):
    """Return an attainable one-sided observation, or None for equivalence."""
    families = tuple(_validated(n, q, k, x) for x in (left, right))
    for points in _levels(n, q, k):
        for side, setting in enumerate(families):
            labels = _partition(points, families[1 - side])
            for p in setting:
                for source in points:
                    target = _image(p, source)
                    if labels[source] == labels[target]:
                        continue
                    word = [q-1] * n
                    positions, wanted = [], []
                    for c, (from_set, to_set) in enumerate(zip(source, target)):
                        positions.extend(from_set)
                        wanted.extend([c] * len(from_set))
                        for i in to_set:
                            word[i] = c
                    return Witness(tuple(word), tuple(positions), tuple(wanted), side)
    return None


def minimize(n, q, k, generators):
    """Greedy generator cover. Returns original indices, with a final deletion pass."""
    gens = _validated(n, q, k, generators)
    levels = list(_levels(n, q, k))

    def count(indices):
        selected = [gens[i] for i in indices]
        return sum(len(set(_partition(points, selected).values())) for points in levels)

    target = count(range(len(gens)))
    selected = []
    current = count(selected)
    while current > target:
        current, choice = min((count([*selected, i]), i)
                              for i in range(len(gens)) if i not in selected)
        selected.append(choice)
    for i in reversed(selected.copy()):
        trial = [j for j in selected if j != i]
        if count(trial) == target:
            selected = trial
    return tuple(selected)
