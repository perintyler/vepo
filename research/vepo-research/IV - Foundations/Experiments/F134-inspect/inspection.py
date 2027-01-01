"""Finite batched test for excess all-failure probability. See INSPECTION.md."""
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from math import comb

from portfolio import full_id
from visibility import syntax


@dataclass(frozen=True)
class Plan:
    trials: int
    widths: tuple[int, ...]
    threshold: int
    cap: int
    false_alarm: Fraction
    worst_miss: Fraction


def partition(n, rounds):
    """Minimize expected reads under the null, ignoring the cap."""
    if (type(n) is not int or type(rounds) is not int
            or not 1 <= n <= 64 or not 1 <= rounds <= 8):
        raise ValueError("expected 1..64 checks and 1..8 rounds")
    prev = [(0, ())] + [(s << s, (s,)) for s in range(1, n + 1)]
    for _ in range(1, rounds):
        # Scale the expected cost for s remaining checks by 2**s.
        prev = [(0, ())] + [
            min(((b << s) + prev[s-b][0], (b,) + prev[s-b][1])
                for b in range(1, s + 1))
            for s in range(1, n + 1)
        ]
    return prev[n][1]


def plan(trials, widths, failure, *, error=Fraction(1, 4)):
    """Smallest hard cap at these widths within the count-threshold test class."""
    if (type(trials) is not int or not 1 <= trials <= 128
            or type(widths) is not tuple or not 1 <= len(widths) <= 8
            or any(type(w) is not int or not 1 <= w <= 64 for w in widths)
            or sum(widths) > 64):
        raise ValueError("expected 1..128 trials and 1..8 positive widths totaling at most 64")
    n = sum(widths)
    if (any(type(p) is not Fraction or p.denominator.bit_length() > 64
            for p in (failure, error))
            or not Fraction(1, 2**n) < failure <= 1 or not 0 < error < Fraction(1, 2)):
        raise ValueError("expected exact separated failure rate and error below one half")
    # Permit the largest possible number of empty trials on acceptance.
    a, d = failure.numerator, failure.denominator
    cdf = []
    mass = 0
    for k in range(trials):
        mass += comb(trials, k) * a**k * (d - a)**(trials - k)
        if mass * error.denominator > d**trials * error.numerator:
            break
        cdf.append(mass)
    if not cdf:
        raise ValueError("insufficient trials for the requested miss probability")

    # Count full uniform words by cost of first success. An empty word is unique.
    end = 0
    hits = []
    for w in widths:
        end += w
        hits.append((end, ((1 << w) - 1) << (n - end)))
    accepted = [0] * (trials * n + 1)
    power = {0: 1}
    for s in range(1, trials + 1):
        nxt = {}
        for cost, count in power.items():
            for price, ways in hits:
                key = cost + price
                nxt[key] = nxt.get(key, 0) + count * ways
        power = nxt
        k = trials - s
        if k < len(cdf):
            choices = comb(trials, k)
            for cost, count in power.items():
                accepted[cost + k * n] += choices * count

    total = 1 << (trials * n)
    rejected = total
    for cap, count in enumerate(accepted):
        rejected -= count
        if rejected * error.denominator <= total * error.numerator:
            # The worst alternatives put a hit in the first batch whenever possible.
            allowed = len(cdf) - 1
            if n > widths[0]:
                allowed = min(allowed, (cap - trials * widths[0]) // (n - widths[0]))
            return Plan(trials, widths, len(cdf), cap, Fraction(rejected, total),
                        Fraction(cdf[allowed], d**trials))
    raise ValueError("insufficient trials to meet both error limits")


def optimize(trials, n, rounds, failure, *, error=Fraction(1, 4)):
    """Minimize the hard cap over small fixed partitions common to all trials."""
    if (type(trials) is not int or not 1 <= trials <= 128 or type(n) is not int
            or not 1 <= n <= 64 or type(rounds) is not int or not 1 <= rounds <= 8):
        raise ValueError("expected 1..128 trials, 1..64 checks and 1..8 rounds")
    r = min(n, rounds)
    if comb(n - 1, r - 1) * (r + 1) * trials**2 * n > 2_000_000:
        raise ValueError("partition search too large, use plan with fixed widths")
    # Splitting a batch cannot increase reads. Full-budget feasibility depends
    # only on n, trials and the rates, so a failure from plan applies to all.
    def candidate(cuts):
        marks = (0,) + cuts + (n,)
        widths = tuple(b - a for a, b in zip(marks, marks[1:]))
        return plan(trials, widths, failure, error=error)

    return min((candidate(c) for c in combinations(range(1, n), r - 1)),
               key=lambda p: (p.cap, p.false_alarm, p.widths))


@dataclass(frozen=True)
class Result:
    design: Plan
    decision: str
    reads: int
    # Each batch contains the immutable target and the ordered path/fault pairs.
    batches: tuple[tuple[tuple[str, tuple[tuple[str, bool], ...]], ...], ...]


def run(deltas, paths, widths, failure, *, error=Fraction(1, 4), inspect=syntax):
    """One revision per trial. True means a fault. Never infer a hit on receipt failure."""
    if type(deltas) is not tuple or type(paths) is not tuple:
        raise ValueError("supply tuples of saved revisions and paths")
    design = plan(len(deltas), widths, failure, error=error)
    if (any(type(x) is not str or not full_id(x) for x in deltas)
            or len(set(deltas)) != len(deltas) or len(paths) != sum(widths)
            or any(type(p) is not str or not p for p in paths)
            or len(set(paths)) != len(paths)):
        raise ValueError("expected unique saved targets and a complete path panel")
    active = deltas
    start = paid = 0
    batches = []
    for w in widths:
        if not active:
            break
        cost = len(active) * w
        if paid + cost > design.cap:
            return Result(design, "reject-cap", paid, tuple(batches))
        names = paths[start:start + w]
        receipts = []
        for delta in active:
            labels = inspect(delta, names)
            if (type(labels) is not dict or set(labels) != set(names)
                    or any(type(v) is not bool for v in labels.values())):
                raise ValueError("expected one boolean fault label per requested path")
            receipts.append((delta, tuple((p, labels[p]) for p in names)))
        batches.append(tuple(receipts))
        paid += cost
        start += w
        active = tuple(delta for delta, items in receipts if all(v for _, v in items))
    decision = "reject-count" if len(active) >= design.threshold else "retain"
    return Result(design, decision, paid, tuple(batches))
