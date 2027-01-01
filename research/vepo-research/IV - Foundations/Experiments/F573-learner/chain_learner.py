"""Learn a minimax two-batch chain inspection policy from partial logs."""

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations


@dataclass(frozen=True, order=True)
class Opening:
    size: int
    a: int
    b: int


@dataclass(frozen=True)
class Log:
    opening: Opening
    seen: tuple[int, int]
    marks: tuple[int, int]

    @property
    def reads(self):
        return sum(x.bit_count() for x in self.seen)


@dataclass(frozen=True)
class Fit:
    opening: Opening
    mean: Fraction
    candidates: int


def _dimensions(n):
    if type(n) is not int or n < 5:
        raise ValueError("expected at least five positions")
    q = (n+2)//3
    return q, 3*q-n


def _low(k):
    return (1 << k) - 1


def _high(n, k):
    return _low(n) ^ _low(n-k)


def _first(x, n):
    return (x & -x).bit_length()-1 if x else n


def _legal(n, a, b, q):
    p = _first(_low(n) ^ b, n)
    end = (_low(n) ^ a).bit_length()
    return max(a.bit_count(), b.bit_count(),
               end-p + (a & _low(p)).bit_count() + (b >> end).bit_count()) <= q


def _check(f):
    if type(f) is not Opening:
        raise ValueError("expected opening")
    q, _ = _dimensions(f.size)
    if (any(type(v) is not int or v < 0 or v >> f.size for v in (f.a, f.b))
            or not _legal(f.size, f.a, f.b, q)):
        raise ValueError("opening outside minimax class")
    return f.size + q


def loggers(size):
    """Use each returned opening on an independently assigned sample."""
    q, s = _dimensions(size)
    return tuple(Opening(size, _high(size, q-s+u), _low(q-u)) for u in range(s+1))


def _extend(base, positions, count):
    for k in range(count+1):
        for extra in combinations(positions, k):
            yield base | sum(1 << i for i in extra)


def candidates(size):
    q, s = _dimensions(size)
    for u in range(s+1):
        for v in range(s-u+1):
            # Exact run lengths exclude the next position along each run.
            p, t = q-u, q-v
            for a in _extend(_high(size, t), range(size-t-1), v):
                for b in _extend(_low(p), range(p+1, size), u):
                    if _legal(size, a, b, q):
                        yield Opening(size, a, b)


def _required(f, marks):
    n, a, b = f.size, f.a, f.b
    hi = (marks[0] & a).bit_length()
    lo = _first(marks[1] & b, n)
    if hi > lo:
        return a, b
    # Sites forced by a mark, plus endpoints of remaining free edges.
    free_a = _low(lo) & ~a
    free_b = _high(n, n-hi) & ~b
    start = min(lo, _first(free_b, n))
    stop = max(hi, free_a.bit_length())
    return a | _high(n, n-start), b | _low(stop)


def _bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask ^= bit


def verify(log):
    """Verify structure and return (cut, witness). Trust the recorded bits."""
    if type(log) is not Log:
        raise ValueError("expected log")
    limit = _check(log.opening)
    n = log.opening.size
    for pair in (log.seen, log.marks):
        if (type(pair) is not tuple or len(pair) != 2
                or any(type(x) is not int or x < 0 or x >> n for x in pair)):
            raise ValueError("invalid site masks")
    if (any(v & ~w for v, w in zip(log.marks, log.seen))
            or log.seen != _required(log.opening, log.marks) or log.reads > limit):
        raise ValueError("inconsistent log")
    a, b = log.marks
    if a.bit_length() > _first(b, n):
        return None, (a.bit_length()-1, _first(b, n))
    cut = (_low(n) ^ (log.seen[0] ^ a)).bit_length()
    if _low(cut) & ~(log.seen[1] ^ b):
        raise ValueError("missing equality cover")
    return cut, None


def inspect(opening, probe, *, budget):
    limit = _check(opening)
    if type(budget) is not int or budget < limit:
        raise ValueError("insufficient budget")
    seen = (0, 0)
    marks = [0, 0]
    request = (opening.a, opening.b)
    for _ in range(2):
        if sum(x.bit_count() for x in request) > limit:
            raise RuntimeError("read limit exceeded")
        batch = tuple((s, i) for s, old, new in zip("AB", seen, request)
                      for i in _bits(new & ~old))
        if not batch:
            break
        answer = probe(batch)
        if (type(answer) is not tuple or len(answer) != len(batch)
                or any(type(v) is not bool for v in answer)):
            raise ValueError("expected one boolean per site in order")
        for (side, i), value in zip(batch, answer):
            if value:
                marks[side == "B"] |= 1 << i
        seen = request
        request = _required(opening, marks)
    out = Log(opening, seen, tuple(marks))
    verify(out)
    return out


def _contains(f, base):
    return not (base.a & ~f.a or base.b & ~f.b)


def learn(size, logs, *, max_scores):
    """Use one fixed logger per candidate. Ties favor smaller mask pairs."""
    bases = loggers(size)
    if type(max_scores) is not int or max_scores < 1:
        raise ValueError("positive integer work limit required")
    groups = {base: [] for base in bases}
    for log in logs:
        verify(log)
        if log.opening not in groups:
            raise ValueError("wrong size or logging policy")
        groups[log.opening].append(log.marks)
    if not all(groups.values()):
        raise ValueError("each logging policy needs observations")

    best = None
    spent = count = 0
    for f in candidates(size):
        group = next(groups[b] for b in bases if _contains(f, b))
        spent += len(group)
        if spent > max_scores:
            raise ValueError("candidate scoring limit exceeded")
        # Missing bits are immaterial because f contains the logging opening.
        total = sum(a.bit_count()+b.bit_count()
                    for a, b in (_required(f, marks) for marks in group))
        row = Fraction(total, len(group)), f
        if best is None or row < best:
            best = row
        count += 1
    return Fit(best[1], best[0], count)
