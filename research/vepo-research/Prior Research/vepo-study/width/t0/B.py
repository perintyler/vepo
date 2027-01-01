from collections import Counter
from itertools import combinations


def blockers(n, edges):
    """Count the edge occurrences shared by each pair of authors."""
    counts = Counter()
    for edge in edges:
        counts.update(combinations(sorted(set(edge)), 2))
    return [(i, j, count) for (i, j), count in sorted(counts.items())]
