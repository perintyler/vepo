"""Estimate the probability at least one member works from partial episodes."""
from fractions import Fraction as Q
from math import comb, isqrt


def score_table(population, draws, order=None):
    """Exact per-episode scores indexed by observed productive draws in a team.

    Each episode draws indices uniformly with replacement from the whole
    population. Repeat draws reuse the same outcome and count with multiplicity.
    Return the score vector and a deterministic downward bias bound.
    """
    if type(population) is not int or type(draws) is not int or not 1 <= draws <= population:
        raise ValueError("require integer 1 <= draws <= population")
    if order is None:
        order = isqrt(40 * population - 1) + 1
    if type(order) is not int or not 2 <= order <= draws + 1:
        raise ValueError("require Fejer order between 2 and draws+1")
    # Elevate T_order(1-2x) to degree draws+1, then divide 1-T by 2*order^2*x.
    extra = draws + 1 - order
    kernel = [(-1)**i * comb(2 * order, 2 * i) for i in range(order + 1)]
    lift = [comb(extra, j) for j in range(extra + 1)]
    scores = []
    for j in range(1, draws + 2):
        numerator = sum(kernel[i] * lift[j-i]
                        for i in range(max(0, j-extra), min(j, order)+1))
        t = Q(numerator, comb(draws + 1, j))
        scores.append(1 - Q(draws + 1, 2 * order**2 * j) * (1 - t))
    return tuple(scores), min(Q(1), Q(population, order**2))


def estimate(scores, histogram):
    """Raw mean and score range. Apply confidence bounds before clipping."""
    counts = tuple(histogram)
    if (len(counts) != len(scores) or not sum(counts)
            or any(type(n) is not int or n < 0 for n in counts)):
        raise ValueError("expected one nonnegative count per score and nonzero total")
    return (sum(x * n for x, n in zip(scores, counts)) / sum(counts),
            max(scores) - min(scores))
