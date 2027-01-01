"""Certify chain reuse in two batches under an untrusted density forecast."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Receipt:
    acquired: tuple[tuple[str, int], ...]
    batches: int
    cut: int | None = None
    witness: tuple[int, int] | None = None

    @property
    def deferred(self):
        return self.cut is None and self.witness is None


def capacity(extra, empty):
    """Largest number of pairs verifiable with this many surplus reads."""
    if any(type(x) is not int or x < 0 for x in (extra, empty)):
        raise ValueError("nonnegative integer allowances required")
    step = empty + 1
    terms = extra // step
    return 3*extra + terms*(2*extra - (terms+1)*step)


def quote(size, empty):
    if type(size) is not int or size < 1:
        raise ValueError("positive integer size required")
    if type(empty) is not int or empty < 0:
        raise ValueError("nonnegative integer empty allowance required")
    low, high = 0, (size+2)//3
    while high-low > 1:
        c = (low+high)//2
        if capacity(c, empty) >= size:
            high = c
        else:
            low = c
    return size + high


def _opening(size, extra, empty):
    if size == 1:
        return (("B", 0),)
    # Start with B^extra A^extra. Fill the central gap first, then gaps
    # at positive multiples of the step outward from the center.
    spare = size - 2*extra
    gaps = [0] * (2*extra + 1)
    for k in range(0, extra, empty+1):
        for j in ((extra-k, extra+k) if k else (extra,)):
            gaps[j] = min(extra-k, spare)
            spare -= gaps[j]
    if spare:
        raise RuntimeError("insufficient gap capacity")
    batch = []
    position = 0
    for j in range(2*extra):
        position += gaps[j]
        batch.append(("B" if j < extra else "A", position))
        position += 1
    return tuple(batch)


def _window(size, empty, seen, last_a, first_b):
    # Sweep possible cuts. Each misplaced zero requires an empty pair.
    missing = sum(side == "B" and not bit for (side, _), bit in seen.items())
    left, right = size+1, -1
    for k in range(size+1):
        if last_a < k <= first_b and missing <= empty:
            left = min(left, k)
            right = k
        missing += (seen.get(("A", k)) is False) - (seen.get(("B", k)) is False)
    if right < 0:
        return None

    # Sites outside these extrema cannot be marked on a target negative.
    top = max((i for i in range(right) if seen.get(("A", i)) is not False), default=-1)
    bottom = min((i for i in range(left, size) if seen.get(("B", i)) is not False),
                 default=size)
    return min(top+1, bottom), top+1


def inspect(size, empty, probe, *, budget):
    """Probe immutable sites. A deferred receipt grants no reuse permission."""
    limit = quote(size, empty)
    if type(budget) is not int or budget < limit:
        raise ValueError("insufficient read budget")
    batch = _opening(size, limit-size, empty)
    seen = {}
    last_a, first_b = -1, size

    for wave in (1, 2):
        if len(seen) + len(batch) > limit:
            raise RuntimeError("read limit exceeded")
        reply = probe(batch)
        if (type(reply) is not tuple or len(reply) != len(batch)
                or any(type(bit) is not bool for bit in reply)):
            raise ValueError("expected one boolean in order per site")
        for (side, i), bit in zip(batch, reply):
            seen[side, i] = bit
            if bit:
                if side == "A":
                    last_a = max(last_a, i)
                else:
                    first_b = min(first_b, i)

        if last_a >= first_b:
            return Receipt(tuple(seen), wave, witness=(last_a, first_b))
        # Count every unread A as potentially marked. Require observed zeros
        # on the B prefix before permitting reuse, regardless of the forecast.
        cut = size
        while cut and seen.get(("A", cut-1)) is False:
            cut -= 1
        if all(seen.get(("B", i)) is False for i in range(cut)):
            return Receipt(tuple(seen), wave, cut=cut)
        if wave == 2:
            break
        interval = _window(size, empty, seen, last_a, first_b)
        if interval is None:
            break
        lo, hi = interval
        batch = tuple((s, i) for s, indices in (("B", range(hi)), ("A", range(lo, size)))
                      for i in indices if (s, i) not in seen)
        if not batch:
            break
    return Receipt(tuple(seen), wave)
