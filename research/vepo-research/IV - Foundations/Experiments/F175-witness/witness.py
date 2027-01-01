"""Verify three-stage syntax checks in two batches. See WITNESS.md."""
from collections import defaultdict
from dataclasses import dataclass
import re

from portfolio import full_id
from reads import Source
from visibility import syntax


@dataclass(frozen=True)
class Probe:
    source: Source
    expected_fault: bool = False


@dataclass(frozen=True)
class Result:
    hint: str
    states: tuple[tuple[int, int, int], ...]
    batches: tuple[tuple[tuple[int, int], ...], ...]


class Rejected(ValueError):
    """The hint did not certify the requested evaluation."""


def _shape(t):
    if type(t) is not int or not 1 <= t <= 4096:
        raise ValueError("expected 1 to 4096 paths")
    r = (t + 3).bit_length() - 1
    return (1 << r) - 4, r - 2


def length(t):
    """Fixed message size, in bits."""
    _, rank = _shape(t)
    return t - 1 - rank


def _syndrome(bits):
    value = 0
    for i, x in enumerate(bits):
        if x:
            value ^= 1 + i // 4
    return value


def _pivots(rank):
    return tuple(4 * ((1 << i) - 1) for i in range(rank))


def _encode(x, a):
    n, rank = _shape(len(x))
    bits = list(x[:n])
    column = _syndrome(bits)
    if column:
        tag = 2 * a[n] + sum(a[:n]) % 2
        bits[4 * (column - 1) + tag] ^= 1
    pivots = set(_pivots(rank))
    return ("".join(str(b) for i, b in enumerate(bits) if i not in pivots)
            + "".join(map(str, x[n + 1:])))


def _decode(t, hint):
    n, rank = _shape(t)
    if type(hint) is not str or len(hint) != length(t) or not re.fullmatch("[01]*", hint):
        raise Rejected("invalid hint length or bit")
    pivots = _pivots(rank)
    data = iter(map(int, hint))
    bits = [0 if i in pivots else next(data) for i in range(n)]
    missing = _syndrome(bits)
    for j, i in enumerate(pivots):
        bits[i] = (missing >> j) & 1
    return bits + [None] + list(data)


class _Panel:
    def __init__(self, paths, inspect):
        if type(paths) is not tuple:
            raise ValueError("expected a tuple of paths")
        _shape(len(paths))
        for row in paths:
            if type(row) is not tuple or len(row) != 5:
                raise ValueError("expected five probes per path")
            for p in row:
                if (type(p) is not Probe or type(p.expected_fault) is not bool
                        or type(p.source) is not Source):
                    raise ValueError("expected Probe records")
                s = p.source
                if (type(s.delta) is not str or not full_id(s.delta)
                        or type(s.path) is not str or len(s.path) > 1024
                        or not re.fullmatch(r"[a-zA-Z0-9_.][a-zA-Z0-9_./-]*\.py", s.path)
                        or any(v in ("", ".", "..") for v in s.path.split("/"))):
                    raise ValueError("expected full saved IDs and literal Python paths")
        self.paths = paths
        self.inspect = inspect
        self.seen = {}
        self.batches = []

    def read(self, requests):
        batch = tuple(requests)
        self.batches.append(batch)
        groups = defaultdict(dict)
        for i, j in batch:
            s = self.paths[i][j].source
            if s not in self.seen:
                groups[s.delta][s.path] = None
        for delta, paths in groups.items():
            names = tuple(paths)
            for start in range(0, len(names), 64):
                part = names[start:start + 64]
                reply = self.inspect(delta, part)
                if (type(reply) is not dict or reply.keys() != set(part)
                        or any(type(k) is not str or type(v) is not bool
                               for k, v in reply.items())):
                    raise ValueError("expected one Boolean per requested path")
                for name in part:
                    self.seen[Source(delta, name)] = reply[name]
        answer = {}
        for i, j in batch:
            p = self.paths[i][j]
            answer[i, j] = int(self.seen[p.source] != p.expected_fault)
        return answer


def prepare(paths, inspect=syntax):
    """Read the true three layers and construct the worker's hint."""
    panel = _Panel(paths, inspect)
    indices = range(len(paths))
    first = panel.read((i, 0) for i in indices)
    x = [first[i, 0] for i in indices]
    middle = panel.read((i, 1 + x[i]) for i in indices)
    a = [middle[i, 1 + x[i]] for i in indices]
    last = panel.read((i, 3 + a[i]) for i in indices)
    states = tuple((x[i], a[i], last[i, 3 + a[i]]) for i in indices)
    return Result(_encode(x, a), states, tuple(panel.batches))


def verify(paths, hint, inspect=syntax):
    """Return the independent trace or raise Rejected on a false prediction."""
    panel = _Panel(paths, inspect)
    t = len(paths)
    n, _ = _shape(t)
    center = _decode(t, hint)
    first = panel.read([(i, 0) for i in range(t)]
                       + [(i, 1 + c) for i, c in enumerate(center) if i != n])
    x = [first[i, 0] for i in range(t)]
    misses = [i for i in range(t) if i != n and center[i] != x[i]]
    if len(misses) > 1 or (misses and misses[0] > n):
        raise Rejected("root predictions disagree")
    need = [n] + misses
    second = [(i, 1 + x[i]) for i in need]
    # Never use the middle output of a wrong root guess.
    a = [first.get((i, 1 + x[i])) for i in range(t)]
    if misses:
        j = misses[0]
        a[n] = (j % 4) // 2
        a[j] = (j & 1) ^ (sum(v for v in a[:n] if v is not None) % 2)
    for i, value in enumerate(a):
        if value is None:
            second.extend(((i, 3), (i, 4)))
        else:
            second.append((i, 3 + value))
    final = panel.read(second)
    for i in need:
        actual = final[i, 1 + x[i]]
        if a[i] is not None and a[i] != actual:
            raise Rejected("unconfirmed middle prediction")
        a[i] = actual
    states = tuple((x[i], a[i], final[i, 3 + a[i]]) for i in range(t))
    return Result(hint, states, tuple(panel.batches))
