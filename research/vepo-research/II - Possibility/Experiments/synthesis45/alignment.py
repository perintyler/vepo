"""Insertion/deletion distance on a sequence of independent binary word menus.

One site is (bit, arms). A constant word uses bit zero and one arm. Binary
sites use a fresh power of two and two arms. Each word is a list of records.
See SYNTHESIS.md for the row invariant, pricing and computational limits.
"""

from dataclasses import dataclass


@dataclass
class Budget:
    rows: int = 0
    blocks: int = 0
    columns: int = 0
    peak_bytes: int = 0

    def charge(self, n, rows, scans, planes):
        self.rows += rows
        self.blocks += rows * ((n + 63) // 64)
        self.columns += scans * (n + 1)
        self.peak_bytes = max(self.peak_bytes, planes * ((n + 8) // 8))
        if (self.rows > 1_600_000 or self.blocks > 200_000_000
                or self.columns > 90_000_000 or self.peak_bytes > 96 * 1024**2):
            raise OverflowError("alignment budget")


def _matches(target):
    masks = {}
    for i, token in enumerate(target):
        masks[token] = masks.get(token, 0) | (1 << i)
    return masks


def distance(word, target, budget):
    """Independent pairwise LCS check of the cost of a single word."""
    if word == target:
        return 0
    budget.charge(len(target), len(word), 0, len(set(target)) + 4)
    masks = _matches(target)
    state = 0
    for token in word:
        union = state | masks.get(token, 0)
        state = union & ~(union - ((state << 1) | 1))
    return len(word) + len(target) - 2 * state.bit_count()


def _fill(zero, seed):
    # Carry-out bits. Seed generates a carry, zero propagates it.
    p = zero | seed
    return ((p + seed) ^ p ^ seed) >> 1


def _step(row, match, full):
    base, low, high = row
    zero = full ^ low
    # Savings relative to deleting the new record. Each plane is a threshold.
    two = _fill(zero, match & zero)
    one = _fill(zero, (match & ~high) | ((low ^ high) & (two << 1)))
    prev = one << 1
    new_low = ((low | match) & ~prev) | ((high | match) & prev & ~(two << 1))
    new_high = (high | match) & ~prev
    return (base + 1, new_low, new_high), one


def _plane(bits, n):
    return format(bits, f"0{n}b")[::-1][:n].encode()


def _pack(chars):
    return int(chars[::-1] or b"0", 2)


def _merge(a, b, n):
    """Pointwise minimum and a bit per target prefix, including length zero."""
    x, low, high = a
    y, other_low, other_high = b
    base = previous = min(x, y)
    winner = bytearray(b"0" * (n + 1))
    winner[0] += y < x
    out_low = bytearray(b"0" * n)
    out_high = out_low.copy()
    planes = (_plane(p, n) for p in (low, high, other_low, other_high))
    for i, (s, t, u, v) in enumerate(zip(*planes)):
        x += 1 + 2 * ord("0") - s - t
        y += 1 + 2 * ord("0") - u - v
        winner[i + 1] += y < x
        current = y if y < x else x
        out_low[i] += current <= previous
        out_high[i] += current < previous
        previous = current
    return (base, _pack(out_low), _pack(out_high)), _pack(winner)


def _end(row, n):
    base, low, high = row
    return base + n - low.bit_count() - high.bit_count()


def _connect(prefix, suffix, n):
    """Minimum alignment cost over all ways of partitioning the target."""
    current = best = prefix[0] + _end(suffix, n)
    for a, b, c, d in zip(_plane(prefix[1], n), _plane(prefix[2], n),
                          _plane(suffix[1], n)[::-1], _plane(suffix[2], n)[::-1]):
        current += c + d - a - b
        if current < best:
            best = current
    return best


def _subtract(row, cost):
    return row[0] - cost, row[1], row[2]


def _advance(row, word, masks, full, trace=None):
    for token in word:
        row, saving = _step(row, masks.get(token, 0), full)
        if trace is not None:
            trace.append(saving)
    return row


def project(sites, target, active, costs, budget):
    """Emit unary lower-bound terms into costs and return the exact raw minimum."""
    n = len(target)
    h = sum(bool(bit) for bit, _ in sites)
    priced = sum(bool(bit & active) for bit, _ in sites)
    rows = sum(len(word) for _, arms in sites for word in arms)
    budget.charge(n, 2 * rows, 2 * (h + priced), 2 * (priced + len(set(target))) + 16)
    full = (1 << n) - 1
    masks = _matches(target[::-1])
    suffix = {}
    row = (0, 0, 0)
    for bit, words in reversed(sites):
        if bit & active:
            suffix[bit] = row
        arms = [_advance(row, reversed(w), masks, full) for w in words]
        row = _merge(*arms, n)[0] if bit else arms[0]
    minimum = _end(row, n)

    masks = _matches(target)
    row = (0, 0, 0)
    for bit, words in sites:
        arms = [_advance(row, w, masks, full) for w in words]
        if bit & active:
            price = tuple(_connect(r, suffix[bit], n) - minimum for r in arms)
            if min(price) != 0:
                raise ArithmeticError("residual optimum changed")
            costs[bit] = price
            arms = [_subtract(r, c) for r, c in zip(arms, price)]
        row = _merge(*arms, n)[0] if bit else arms[0]
    if _end(row, n) != minimum:
        raise ArithmeticError("invalid projection")
    return minimum


def best(sites, target, pinned, mask, budget, *, subtract=None):
    """Return cost and unpinned witness bits. Omit traceback on residual queries."""
    n = len(target)
    trace = subtract is None
    rows = joins = 0
    for bit, words in sites:
        if bit & pinned:
            rows += len(words[bool(bit & mask)])
        else:
            rows += sum(map(len, words))
            joins += bool(bit)
    budget.charge(n, rows, joins, len(set(target)) + 16 + (rows + joins if trace else 0))
    masks = _matches(target)
    full = (1 << n) - 1
    row = (0, 0, 0)
    history = []
    for bit, words in sites:
        arms = []
        records = []
        for i, word in enumerate(words):
            if bit & pinned and i != bool(bit & mask):
                continue
            savings = [] if trace else None
            arm = _advance(row, word, masks, full, savings)
            if not trace and bit in subtract:
                arm = _subtract(arm, subtract[bit][i])
            arms.append(arm)
            if trace:
                records.append((word, savings))
        row, winner = _merge(*arms, n) if len(arms) == 2 else (arms[0], 0)
        if trace:
            history.append((bit, records, winner))

    j = n
    chosen = 0
    for bit, records, winner in reversed(history):
        take = (winner >> j) & 1
        if take:
            chosen |= bit
        word, savings = records[take]
        for token, plane in zip(reversed(word), reversed(savings)):
            if j and plane & (1 << (j - 1)):
                # Match at the rightmost eligible target record, insert the rest.
                j = (masks[token] & ((1 << j) - 1)).bit_length() - 1
                if j < 0:
                    raise ArithmeticError("missing traceback match")
    return _end(row, n), chosen
