"""Exact expected dispatch for named, path-local diagnostic receipts."""
from dataclasses import dataclass
from fractions import Fraction
from functools import cache

from capacity import bits
from portfolio import require


@dataclass(frozen=True)
class Plan:
    probes: tuple[int, ...]
    expected_calls: Fraction
    one_fault: bool


@dataclass(frozen=True)
class Result:
    faulty: int
    observed: int
    inferred_clean: int
    plan: Plan


def dispatch(mask):
    size = mask.bit_count()
    return 1 + size + 2 * (size > 1)


def plan(legal, budget, masses, *, one_fault=False):
    """Minimize CLI calls with a hard syntax-target cap. First mass is clean.

    Integer weights, including zeros, specify the objective only. Every case
    remains obligatory. Default mode collects all labels for any fault pattern.
    """
    legal = frozenset(legal)
    weights = tuple(masses)
    n = len(weights) - 1
    require(type(one_fault) is bool, "explicit boolean required")
    require(type(budget) is int and budget >= 0, "invalid budget")
    require(n >= 1 and all(type(w) is int and w >= 0 for w in weights)
            and sum(weights) > 0, "invalid clean and per-path weights")
    require(0 in legal and all(type(m) is int and 0 <= m < 1 << n for m in legal)
            and all(m ^ b in legal for m in legal for b in bits(m)),
            "expected hereditary masks")
    pool = (1 << n) - 1
    require(all(b in legal for b in bits(pool)), "unreachable proposal")
    total = sum(weights)

    @cache
    def visit(left, slots):
        if not left:
            return 0, ()
        if not slots:
            return None
        reach = (weights[0] + sum(weights[b.bit_length()] for b in bits(left))
                 if one_fault else total)
        best = None
        mask = left
        while mask:
            if mask in legal:
                tail = visit(left ^ mask, slots - 1)
                if tail is not None:
                    candidate = (reach * dispatch(mask) + tail[0], (mask,) + tail[1])
                    if best is None or candidate < best:
                        best = candidate
            mask = (mask - 1) & left
        return best

    optimum = visit(pool, min(n, budget))
    require(optimum is not None, "syntax budget infeasible")
    cost, masks = optimum
    return Plan(masks, n + Fraction(cost, total), one_fault)


def execute(session, budget, masses, *, one_fault=False):
    """Plan from scratch for a fresh Session. Pass one_fault=True only by contract."""
    weights = tuple(masses)
    require(len(weights) == 1 + len(session.proposals), "wrong prior dimension")
    require(not session.trace, "use a fresh session")
    schedule = plan(session.legal, budget, weights, one_fault=one_fault)
    found = observed = 0
    for mask in schedule.probes:
        fault = session.probe(mask)
        require(type(fault) is int and fault >= 0 and not fault & ~mask, "bad label mask")
        observed |= mask
        found |= fault
        if one_fault and found:
            require(found.bit_count() == 1, "observed multiple faults")
            break
    pool = (1 << len(session.proposals)) - 1
    return Result(found, observed, pool ^ observed, schedule)
