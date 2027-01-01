"""Audit a read-once proposal using only exact equality replies."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Audit:
    accept: bool | None
    exact: bool
    probes: int
    mismatches: int


def _unknown(total, known, randbelow):
    # Compress the available set into slots [0, n), filling holes with
    # available tail values. Then perform a lazy Fisher-Yates shuffle.
    n = total - len(known)
    tail = (t for t in range(n, total) if t not in known)
    slots = {t: next(tail) for t in known if t < n}
    while n:
        j = randbelow(n)
        if type(j) is not int or not 0 <= j < n:
            raise ValueError('invalid random index')
        choice = slots.get(j, j)
        n -= 1
        if j != n:
            slots[j] = slots.get(n, n)
        slots.pop(n, None)
        yield choice


def _decision(total, good, bad, misses, hits, a, b, odds):
    if misses > good and hits > total - bad:
        raise ValueError('inconsistent with both promises')
    if misses > good:
        return False, True
    if hits > total - bad:
        return True, True
    if a >= odds * b:
        return True, False
    if b >= odds * a:
        return False, False
    return None, False


def audit_once(k, budget, equal, randbelow, *, known=None, odds=100, limit=1000):
    """Check a proposed read-once function against a fixed noisy oracle.

    Both the candidate and the underlying clean target must admit a
    read-once realization. The oracle may differ from the latter on at
    most budget masks. equal(mask) must give the true equality bit between
    the proposal and that oracle. known maps previously observed masks
    to such bits for this same proposal. randbelow must draw independent
    uniform random indices, fresh after fixing the proposal and known.

    Each call has probability at most 1/odds of returning a wrong decision
    under these assumptions. An inconclusive result has accept=None.
    exact denotes a counting proof, still conditional on the promises.
    The mismatch count includes known comparisons. Probes exclude them.
    """
    if (any(type(n) is not int for n in (k, budget, odds, limit)) or k < 0
            or not 0 <= 8 * budget < 1 << k or odds < 2 or limit < 0):
        raise ValueError('invalid audit parameters')
    size = 1 << k
    known = {} if known is None else dict(known)
    if any(type(t) is not int or not 0 <= t < size or type(v) is not bool
           for t, v in known.items()):
        raise ValueError('invalid previous observations')
    prior = len(known) - sum(known.values())
    total = size - len(known)
    good = budget - prior
    bad = (size + 3) // 4 - budget - prior
    misses = hits = 0
    a = b = 1
    unseen = _unknown(size, known, randbelow)
    while True:
        choice, exact = _decision(total, good, bad, misses, hits, a, b, odds)
        if choice is not None or misses + hits >= limit:
            return Audit(choice, exact, misses + hits, misses + prior)
        same = equal(next(unseen))
        if type(same) is not bool:
            raise ValueError('expected an exact equality bit')
        if same:
            a *= total - good - hits
            b *= total - bad - hits
            hits += 1
        else:
            a *= good - misses
            b *= bad - misses
            misses += 1
