"""Exact deadline planner for small portfolios of independently testable changes.

Tests are legal subsets of a downward-closed family. Each returns one fault bit.
Promise: zero or one proposal is defective and no interactions alter a result.
A plan selects a portfolio for diagnosis, not a mutually mergeable release.
Masks are nonnegative integers. See README.md for the Vepo bridge.
"""
from collections import defaultdict
from itertools import combinations_with_replacement


def bits(mask):
    if type(mask) is not int or mask < 0:
        raise ValueError("expected a nonnegative integer mask")
    while mask:
        yield mask & -mask
        mask &= mask - 1


def signature(bit, probes):
    return sum(1 << i for i, mask in enumerate(probes) if bit & mask)


def plans(legal, widths):
    """Map every feasible portfolio to a witness for its all-clean branch.

    Enumerates all single-wave tests and subsets, exponential in portfolio
    size and width. Empty masks stand for unused slots. A positive signature
    names one class which must fit the remaining binary transcript budget.
    """
    legal = frozenset(legal)
    if 0 not in legal or any(m ^ b not in legal for m in legal for b in bits(m)):
        raise ValueError("legal masks must be downward closed and include zero")
    widths = tuple(widths)
    if any(type(w) is not int or w < 0 for w in widths):
        raise ValueError("expected nonnegative integer widths")
    remaining = sum(widths)
    witnesses = {0: ()}
    for width in widths:
        remaining -= width
        waves = {}
        for probes in combinations_with_replacement(sorted(legal), width):
            active = 0
            for m in probes:
                active |= m
            if active in waves:
                continue
            sizes = defaultdict(int)
            for b in bits(active):
                sizes[signature(b, probes)] += 1
            if (max(sizes.values(), default=1) - 1).bit_length() <= remaining:
                waves[active] = probes
        # A later wave can omit all previously cleared proposals.
        updated = {}
        for pool, prefix in witnesses.items():
            for active, probes in waves.items():
                if not pool & active:
                    updated.setdefault(pool | active, prefix + (probes,))
        witnesses = updated
    return witnesses


def choose(witnesses, values):
    """Maximize certified proposal value. Ties favor smaller numeric masks."""
    def score(pool):
        return sum(values[b.bit_length()-1] for b in bits(pool))
    pool = max(witnesses, key=lambda p: (score(p), -p))
    return pool, score(pool), witnesses[pool]


def diagnose(waves, observe):
    """Run a plans() witness. Return a one-hot culprit or zero.

    observe receives an ordered tuple of nonempty probe masks for one wave,
    returns matching fault bits, and must raise on unknown, refusal or error.
    An inconsistent tape may be caught, but the fault promise is external.
    """
    candidates = None
    for wave in waves:
        probes = wave
        if candidates is not None:
            if len(candidates) == 1:
                break
            probes = tuple(sum(bit for j, bit in enumerate(candidates)
                               if (j >> i) & 1) for i in range(len(wave)))
        probes = tuple(m for m in probes if m)
        answers = tuple(observe(probes)) if probes else ()
        if len(answers) != len(probes) or any(type(x) is not int or x not in (0, 1)
                                              for x in answers):
            raise ValueError("missing or invalid response")
        code = sum(x << i for i, x in enumerate(answers))
        if candidates is None:
            if not code:
                continue
            # The class lies inside every probe with a fault bit.
            first = probes[(code & -code).bit_length()-1]
            candidates = tuple(bits(first))
        candidates = tuple(b for b in candidates if signature(b, probes) == code)
        if not candidates:
            raise ValueError("unreachable signature")
    if candidates is None:
        return 0
    if len(candidates) != 1:
        raise ValueError("unresolved fault")
    return candidates[0]
