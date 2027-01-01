"""Verify two alternative pairs per row with one hint bit per two rows."""
import re

from alternatives import Result, _fetch, _forced, _validate
from directed import Advice
from visibility import syntax
from witness import Rejected


class _Panel:
    def __init__(self, panel, inspect):
        if type(panel) is not tuple or not 1 <= len(panel) <= 4096:
            raise ValueError("expected a tuple of 1 to 4096 rows")
        _validate(panel)
        self.panel = panel
        self.inspect = inspect
        self.cache = {}
        self.rows = [[None] * 4 for _ in panel]
        self.batches = []

    def read(self, requests):
        batch = tuple(requests)
        if not batch:
            return
        self.batches.append(batch)
        _fetch(self.panel, batch, self.cache, self.inspect)
        for i, j in batch:
            p = self.panel[i][j]
            self.rows[i][j] = self.cache[p.source] == p.expected_fault


def prepare(panel, inspect=syntax):
    """Privately inspect one position per row. Only the hint goes to the verifier."""
    p = _Panel(panel, inspect)
    n = len(panel)
    p.read((i, 0) for i in range(0, n, 2))
    p.read((i + 1, 2 if p.rows[i][0] else 0) for i in range(0, n - 1, 2))
    bits = []
    for i in range(0, n, 2):
        a = p.rows[i][0]
        if i + 1 == n:
            bit = a
        else:
            bit = not p.rows[i + 1][2] if a else p.rows[i + 1][0]
        bits.append(str(int(bit)))
    return Advice("".join(bits), tuple(p.batches), len(p.cache))


def _pair(wave, first, second, bit):
    # Indices 0..7 correspond to a,b,c,d and e,f,g,h in SWITCH.md.
    index = 1 if bit else 3
    if wave == 0:
        return (4 + index,)
    if second[index] != bit:
        if wave == 1:
            return (0,)
        if first[0]:
            return 1, 2, 3, 6
        return (2, 3, 6, 7) if bit else (2, 3, 4, 6)
    if wave == 1:
        return 1, 4
    if second[0] == bit:
        return (0, 2, 3) if first[1] else (2, 3)
    extra = 6 if bit else 5
    return (0, extra) if first[1] else (2, 3, extra)


def _requests(wave, rows, bits):
    for k, bit in enumerate(bits):
        i = 2 * k
        if i + 1 < len(rows):
            for j in _pair(wave, rows[i], rows[i + 1], bit):
                yield i + j // 4, j % 4
        elif wave == 0:
            # An unpaired row uses a prediction of a.
            yield i, int(bit)
        elif wave == 1:
            if bit and rows[i][1]:
                yield i, 0
            else:
                yield i, 2
                yield i, 3


def verify(panel, hint, inspect=syntax):
    """Check the full panel independently or reject an inconclusive schedule."""
    p = _Panel(panel, inspect)
    if (type(hint) is not str or len(hint) != (len(panel) + 1) // 2
            or not re.fullmatch("[01]+", hint)):
        raise Rejected("expected one bit per row pair, including any unpaired row")
    bits = tuple(c == "1" for c in hint)
    for wave in range(3):
        p.read(_requests(wave, p.rows, bits))
    return Result(tuple(map(_forced, p.rows)), tuple(p.batches), len(p.cache))
