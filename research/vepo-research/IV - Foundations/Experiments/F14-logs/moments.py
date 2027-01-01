"""One-success recruitment from exact low-order joint probabilities."""
from fractions import Fraction as Q
from itertools import combinations
from math import prod


def _chebyshev(d, x):
    a, b = Q(1), x
    for _ in range(d):
        a, b = b, 2 * x * b - a
    return a


def coefficients(k, d):
    """Return guaranteed fraction and weights in the binomial basis."""
    if type(d) is not int or type(k) is not int or not 1 <= d <= k:
        raise ValueError("need integers 1 <= d <= k")
    if d == k:
        return Q(1), tuple(Q((-1)**(i+1)) for i in range(1, k+1))
    peak = _chebyshev(d, Q(k+1, k-1))
    row = [(peak - _chebyshev(d, Q(k+1-2*i, k-1))) / (peak+1)
           for i in range(d+1)]
    weights = []
    for _ in range(d):
        row = [b-a for a, b in zip(row, row[1:])]
        weights.append(row[0])
    return (peak-1)/(peak+1), tuple(weights)


def recommend(n, k, d, joint):
    """Exhaustive planner. joint(indices) gives probability all named items work.

    Return team, bounds on its chance of at least one success, and guaranteed
    fraction of optimum. Requires exact, mutually consistent probabilities.
    """
    if type(n) is not int or type(k) is not int or n < k:
        raise ValueError("need integers n >= k")
    factor, weights = coefficients(k, d)
    marginals = {}
    for size in range(1, d+1):
        for indices in combinations(range(n), size):
            p = Q(joint(indices))
            if not 0 <= p <= 1:
                raise ValueError("invalid probability")
            marginals[indices] = p

    def estimate(team):
        return sum(w * sum(marginals[t] for t in combinations(team, i))
                   for i, w in enumerate(weights, 1))

    team = max(combinations(range(n), k), key=estimate)
    lower = estimate(team)
    return team, lower, min(Q(1), lower/factor), factor


def burst_model(k, d):
    """Signed interpolation nodes for the matching impossibility example."""
    if type(d) is not int or type(k) is not int or not 1 <= d <= k:
        raise ValueError("need integers 1 <= d <= k")
    nodes = [Q(j*j, d*d) for j in range(1, d+1)]
    return tuple((p, -prod(t / (t-p) for t in nodes if t != p)/(k*p))
                 for p in nodes)
