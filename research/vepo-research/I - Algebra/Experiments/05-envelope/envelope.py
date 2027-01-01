"""Reusable score columns for a pair of exposed old Delta IDs. All distances count edges."""
from collections import deque
from fractions import Fraction
from itertools import pairwise


def distances(parents, source):
    result = {source: 0}
    queue = deque([source])
    while queue:
        child = queue.popleft()
        for parent in parents[child]:
            if parent not in result:
                result[parent] = result[child] + 1
                queue.append(parent)
    return result


def supported(left, right):
    """Give each possible old winner a witnessing pair of multiplicities.

    On mixed queries minimize the affine score right + t*(left-right).
    Lines present at only one breakpoint must survive until lexical arbitration.
    """
    lines = {}
    for v in left.keys() & right.keys():
        slope = left[v] - right[v]
        key = right[v], v
        if slope not in lines or key < lines[slope]:
            lines[slope] = key

    hull = []
    for slope, (intercept, vertex) in sorted(lines.items(), reverse=True):
        start = None
        while hull:
            m, b, _, prior = hull[-1]
            start = Fraction(intercept - b, m - slope)
            if prior is None or start >= prior:
                break
            hull.pop()
        hull.append((slope, intercept, vertex, start))

    winners = {}
    ties = {}
    for index, (_, _, v, start) in enumerate(hull):
        lo = max(0, start) if start is not None else 0
        hi = min(1, hull[index + 1][3]) if index + 1 < len(hull) else 1
        if lo < hi:
            midpoint = (Fraction(lo) + hi) / 2
            winners[v] = midpoint.numerator, midpoint.denominator - midpoint.numerator
    for prior, current in pairwise(hull):
        point = current[3]
        if 0 < point < 1:
            ties[point] = min(ties.get(point, prior[2]), current[2])
    for point, v in ties.items():
        winners[v] = point.numerator, point.denominator - point.numerator
    return winners


class History:
    """Only the two initial names and subsequent appends can be queried."""

    def __init__(self, parents, a, b):
        if a == b:
            raise ValueError("use distinct interface IDs")
        left, right = distances(parents, a), distances(parents, b)
        self.witness = supported(left, right)
        self.witness.update({a: (2, 0), b: (0, 2)})
        self.rows = {s: {v: d[v] for v in self.witness if v in d}
                     for s, d in [(a, left), (b, right)]}

    def append(self, new, parents):
        # Callers guarantee global freshness, even against omitted columns.
        if new in self.witness or new in self.rows:
            raise ValueError("reused ID")
        row = {new: 0}
        for parent in parents:
            for v, d in self.rows[parent].items():
                if v not in row or row[v] > d + 1:
                    row[v] = d + 1
        self.rows[new] = row

    def observe(self, inputs):
        def choose(word):
            if len(word) < 2:
                return None
            common = set(self.rows[word[0]])
            for s in word[1:]:
                common.intersection_update(self.rows[s])
            return min(common, key=lambda v: (sum(self.rows[s][v] for s in word), v), default=None)
        unique = list(dict.fromkeys(inputs))
        heads = tuple(v for v in unique if not any(s != v and v in self.rows[s] for s in unique))
        return heads, choose(heads), choose(inputs)
