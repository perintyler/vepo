"""Pure in-memory research model. Byte offsets are half-open. No disk or Git calls."""
from __future__ import annotations
from hashlib import sha256
from typing import Callable
from bisect import bisect_left
from dataclasses import dataclass, replace


def raw(data):
    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise TypeError("expected a byte buffer")
    return bytes(data)


def offsets(*values):
    if any(type(v) is not int for v in values):
        raise TypeError("expected integer offsets")


@dataclass(frozen=True, eq=False)
class Source:
    label: str
    data: bytes
    lf: tuple[int, ...]

    @classmethod
    def pin(cls, label, data):
        # One trusted import. Production must ensure durability and verify identity.
        data = raw(data)
        return cls(label, data, tuple(i for i, byte in enumerate(data) if byte == 10))


    def __len__(self):
        return len(self.data)

    def chunks(self, lo, hi):
        yield memoryview(self.data)[lo:hi]


@dataclass(frozen=True, eq=False)
class Indexed:
    """Logical base backed by an immutable object. Checkout bytes are optional hints."""
    label: str
    length: int
    lf: tuple[int, ...]
    block: int
    digests: tuple[bytes, ...]
    checkout: Callable[[int, int], bytes]
    fallback: Callable[[int, int], bytes]

    @classmethod
    def index(cls, trusted, block, checkout, fallback):
        offsets(block)
        if block < 1:
            raise ValueError("invalid block length")
        sums = tuple(sha256(trusted.data[a:a+block]).digest()
                     for a in range(0, len(trusted), block))
        return cls(trusted.label, len(trusted), trusted.lf, block, sums, checkout, fallback)

    def __len__(self):
        return self.length

    def chunks(self, lo, hi):
        for a in range(lo // self.block * self.block, hi, self.block):
            b = min(a + self.block, self.length)
            for fetch in (self.checkout, self.fallback):
                try:
                    local = raw(fetch(a, b))  # immutable copy before validation
                except OSError:
                    continue
                if len(local) == b - a and sha256(local).digest() == self.digests[a // self.block]:
                    yield memoryview(local)[max(lo - a, 0):min(hi, b) - a]
                    break
            else:
                raise OSError("no verified source for pinned block")


@dataclass(frozen=True, eq=False)
class Leaf:
    source: Source | Indexed
    start: int
    size: int
    lines: int
    height: int = 1


@dataclass(frozen=True, eq=False)
class Branch:
    left: Leaf | Branch
    right: Leaf | Branch
    size: int
    lines: int
    height: int


def size(t):
    return t.size if t else 0


def span(src, a=0, b=None):
    if b is None:
        b = len(src)
    offsets(a, b)
    if not 0 <= a <= b <= len(src):
        raise ValueError("invalid source range")
    if a == b:
        return None
    count = bisect_left(src.lf, b) - bisect_left(src.lf, a)
    return Leaf(src, a, b - a, count)


def pair(a, b):
    return Branch(a, b, a.size + b.size, a.lines + b.lines, 1 + max(a.height, b.height))


def balance(a, b):
    if a.height > b.height + 1:
        x, y = a.left, a.right
        if x.height >= y.height:
            return pair(x, pair(y, b))
        return pair(pair(x, y.left), pair(y.right, b))
    if b.height > a.height + 1:
        x, y = b.left, b.right
        if y.height >= x.height:
            return pair(pair(a, x), y)
        return pair(pair(a, x.left), pair(x.right, y))
    return pair(a, b)


def join(a, b):
    if not a or not b:
        return a or b
    if a.height > b.height + 1:
        return balance(a.left, join(a.right, b))
    if b.height > a.height + 1:
        return balance(join(a, b.left), b.right)
    return pair(a, b)


def split(t, offset):
    offsets(offset)
    if not 0 <= offset <= size(t):
        raise ValueError("invalid offset")
    if offset == 0:
        return None, t
    if offset == t.size:
        return t, None
    if isinstance(t, Leaf):
        mid = t.start + offset
        return span(t.source, t.start, mid), span(t.source, mid, t.start + t.size)
    if offset < t.left.size:
        a, b = split(t.left, offset)
        return a, join(b, t.right)
    a, b = split(t.right, offset - t.left.size)
    return join(t.left, a), b


def ranges(t, a, b):
    """Yield only the original buffers and subranges needed by a reader."""
    offsets(a, b)
    if not 0 <= a <= b <= size(t):
        raise ValueError("invalid range")
    if a == b:
        return
    if isinstance(t, Leaf):
        yield t.source, t.start + a, t.start + b
        return
    mid = t.left.size
    if a < mid:
        yield from ranges(t.left, a, min(b, mid))
    if b > mid:
        yield from ranges(t.right, max(0, a - mid), b - mid)


def read(t, a=0, b=None):
    return b"".join(chunk for src, lo, hi in ranges(
        t, a, size(t) if b is None else b) for chunk in src.chunks(lo, hi))


def after_lf(t, n):
    if n <= 0 or not t:
        return 0
    if n > t.lines:
        return t.size
    if isinstance(t, Leaf):
        i = bisect_left(t.source.lf, t.start) + n - 1
        return t.source.lf[i] + 1 - t.start
    if n <= t.left.lines:
        return after_lf(t.left, n)
    return t.left.size + after_lf(t.right, n - t.left.lines)


def lines(t, start, end):
    total = 0 if not t else t.lines + int(after_lf(t, t.lines) < t.size)
    offsets(start, end)
    if not 1 <= start <= end:
        raise ValueError("invalid line range")
    return read(t, after_lf(t, start - 1), after_lf(t, end)), total


def splice(t, a, b, data, label="edit"):
    offsets(a, b)
    if not 0 <= a <= b <= size(t):
        raise ValueError("invalid splice")
    left, rest = split(t, a)
    _, right = split(rest, b - a)
    return join(join(left, span(Source.pin(label, data))), right)


def matches(t, needle):
    """Streaming KMP, returning nonoverlapping byte offsets across pieces."""
    needle = raw(needle)
    if not needle:
        raise ValueError("empty search is outside the model")
    prefix = [0] * len(needle)
    k = 0
    for i in range(1, len(needle)):
        while k and needle[i] != needle[k]:
            k = prefix[k - 1]
        k += int(needle[i] == needle[k])
        prefix[i] = k
    k = pos = 0
    for src, a, b in ranges(t, 0, size(t)):
        for chunk in src.chunks(a, b):
            for c in chunk:
                while k and c != needle[k]:
                    k = prefix[k - 1]
                k += int(c == needle[k])
                pos += 1
                if k == len(needle):
                    yield pos - k
                    k = 0


@dataclass(frozen=True, eq=False)
class Version:
    # Single regular file only. The immutable object itself acts as an opaque token.
    path: str
    body: Leaf | Branch | None
    executable: bool = False


class Stale(Exception):
    pass


@dataclass(frozen=True, eq=False)
class Proposal:
    # Internal transaction record. Never deserialize this from the client.
    expected: Version
    result: Version


class Task:
    """Sequential specification. A production compare-and-swap must be transactional."""
    def __init__(self, head):
        # Each task gets a fresh token, even when the entire byte tree is shared.
        self.head = replace(head)

    def fork(self):
        return Task(self.head)

    def _check(self, expected):
        if self.head is not expected:
            raise Stale("keep both revisions")

    def prepare(self, expected, a, b, data):
        self._check(expected)
        return Proposal(expected, replace(expected, body=splice(expected.body, a, b, data)))

    def publish(self, proposal):
        self._check(proposal.expected)
        self.head = replace(proposal.result)
        return self.head

    def edit(self, expected, a, b, data):
        return self.publish(self.prepare(expected, a, b, data))

    def rename(self, expected, path):
        return self.publish(Proposal(expected, replace(expected, path=path)))

    def restore(self, expected, snapshot):
        # Only explicit restore is allowed to replace the whole current revision.
        return self.publish(Proposal(expected, snapshot))
