"""Experimental coordinate codecs. The exact source is supplied independently.

A splice is (start record, records removed, literal replacement bytes).
Only LF ends a record. A final unterminated nonempty record counts once.
One record must remain between consecutive source intervals.
"""
from bisect import bisect_left, bisect_right
from itertools import accumulate
from math import comb

type Splice = tuple[int, int, bytes]
GAP, RANK, OLD, ONE, THREE = range(5)
RADII = {OLD: 0, ONE: 1, THREE: 3}


def offsets(data: bytes) -> tuple[int, ...]:
    return (0, *(i + 1 for i, x in enumerate(data) if x == 10),
            *((len(data),) if data and data[-1] != 10 else ()))


def _require(condition):
    if not condition:
        raise ValueError("invalid edit frame or source")


def _u(value):
    _require(0 <= value < 1 << 63)
    out = bytearray()
    while value >= 128:
        out.append((value & 127) | 128)
        value >>= 7
    out.append(value)
    return bytes(out)


class _Reader:
    def __init__(self, data):
        self.data = data
        self.p = 0

    def take(self, length):
        _require(0 <= length <= len(self.data) - self.p)
        start = self.p
        self.p += length
        return self.data[start:self.p]

    def number(self):
        value = 0
        for shift in range(0, 63, 7):
            x = self.take(1)[0]
            value |= (x & 127) << shift
            if x < 128:
                _require(x != 0 or shift == 0)
                return value
        raise ValueError("oversized length")


def _size(count):
    return ((count - 1).bit_length() + 7) // 8


def _colex(m, h, *, points=None, value=0):
    """One descending combinadic scan for either ranking or unranking."""
    _require(0 <= h <= m)
    if not h:
        return 0 if points is not None else []
    x, k = m - 1, h
    weight = comb(x, k)
    selected = []
    while k:
        take = points[k-1] == x if points is not None else value >= weight
        if take:
            selected.append(x)
            value += weight if points is not None else -weight
            if k == 1:
                break
            weight = weight * k // x
            k -= 1
        else:
            _require(x >= k)
            weight = weight * (x-k) // x
        x -= 1
    if points is not None:
        return value
    _require(value == 0)
    return selected[::-1]


def _matches(source, at, index, width, radius, left, right, pattern):
    n = len(at) - 1
    _require(0 <= left <= radius and 0 <= right <= radius)
    if not pattern:
        _require(left + width + right == 0)
        if radius:
            _require(n == 0)
        return at if not n else range(n + 1)
    result = []
    p = source.find(pattern)
    while p >= 0:
        row = index.get(p)
        if row is not None and index.get(p+len(pattern)) == row+left+width+right:
            start = row+left
            if min(radius, start) == left and min(radius, n-start-width) == right:
                result.append(start)
        p = source.find(pattern, p+1)
    _require(result)
    return result


def _pinned(source, at, changes, radius):
    n, h = len(at)-1, len(changes)
    index = {p: i for i, p in enumerate(at)}
    raw, hints = bytearray(), bytearray()
    bits = 0
    for i, (p, width, _) in enumerate(changes):
        a, b = min(radius, p), min(radius, n-p-width)
        body = source[at[p-a]:at[p+width+b]]
        if radius:
            raw.append(4*a+b)
        if width or radius:
            raw.extend(_u(len(body)))
            raw.extend(body)
        options = _matches(source, at, index, width, radius, a, b, body)
        prev = sum(changes[i-1][:2]) if i else -1
        stop = changes[i+1][0] if i+1 < h else n+1
        if bisect_left(options, stop-width) - bisect_right(options, prev) > 1:
            bits |= 1 << i
            hints.extend(_u(p))
    return raw + bits.to_bytes((h+7)//8, 'little') + hints


def encode(source: bytes, changes: list[Splice], mode: int) -> bytes:
    at = offsets(source)
    n, h = len(at)-1, len(changes)
    _require(mode in (GAP, RANK, *RADII))
    result = bytearray([mode])
    result.extend(_u(h))
    prev = total = 0
    address = bytearray()
    shifted = []
    for p, width, payload in changes:
        _require(prev <= p and width >= 0 and p+width <= n)
        result.extend(_u(width))
        result.extend(_u(len(payload)))
        result.extend(payload)
        if mode == GAP:
            address.extend(_u(p-prev))
        shifted.append(p-total)
        total += width
        prev = p+width+1
    if mode == RANK:
        m = n-total+1
        value = _colex(m, h, points=shifted)
        address.extend(value.to_bytes(_size(comb(m,h)), 'little'))
    if mode in RADII:
        address = _pinned(source, at, changes, RADII[mode])
    return bytes(result+address)


def _locations(source, at, widths, r, reader):
    index = {p:i for i,p in enumerate(at)}
    choices = []
    for width in widths:
        a,b = divmod(reader.take(1)[0],4) if r else (0,0)
        pattern = reader.take(reader.number()) if width or r else b''
        choices.append(_matches(source, at, index, width, r, a, b, pattern))
    bits = int.from_bytes(reader.take((len(widths)+7)//8), 'little')
    _require(bits < 1 << len(widths))
    end = -1
    earliest = []
    for i, width in enumerate(widths):
        if bits >> i & 1:
            p = reader.number()
            _require(p in choices[i])
            choices[i] = [p]
        k = bisect_right(choices[i], end)
        _require(k < len(choices[i]))
        earliest.append(choices[i][k])
        end = earliest[-1]+width
    stop = len(at)
    for i in reversed(range(len(widths))):
        k = bisect_left(choices[i], stop-widths[i])
        _require(k and earliest[i] == choices[i][k-1])
        stop = earliest[i]
    return earliest


def decode(source: bytes, frame: bytes) -> list[Splice]:
    """Recover exact placements. Requires already authenticated, bounded data."""
    reader = _Reader(frame)
    mode, h = reader.take(1)[0], reader.number()
    at = offsets(source)
    n = len(at)-1
    _require(h <= n+1 and mode in (GAP, RANK, *RADII))
    widths, values = [], []
    for _ in range(h):
        widths.append(reader.number())
        values.append(reader.take(reader.number()))
    m = n - sum(widths) + 1
    _require(h <= m)
    if mode == GAP:
        end = 0
        positions = []
        for width in widths:
            p = end + reader.number()
            _require(p+width <= n)
            positions.append(p)
            end = p+width+1
    elif mode == RANK:
        count = comb(m,h)
        value = int.from_bytes(reader.take(_size(count)), 'little')
        _require(value < count)
        shifted = _colex(m, h, value=value)
        positions = [x+offset for x,offset in zip(shifted,accumulate(widths,initial=0))]
    else:
        positions = _locations(source, at, widths, RADII[mode], reader)
    _require(reader.p == len(frame))
    return list(zip(positions,widths,values))


def apply(source: bytes, changes: list[Splice]) -> bytes:
    at = offsets(source)
    parts = []
    end = 0
    for p, width, body in changes:
        _require(p >= end + bool(parts) and width >= 0 and p+width < len(at))
        parts.extend((source[at[end]:at[p]], body))
        end = p+width
    return b''.join([*parts,source[at[end]:]])
