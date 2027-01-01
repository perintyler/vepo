from collections import Counter
from itertools import combinations


def blockers(n, edges):
    counts = Counter()
    for edge in edges:
        counts.update(combinations(sorted(set(edge)), 2))
    return [(i, j, counts[i, j]) for i, j in sorted(counts)]
