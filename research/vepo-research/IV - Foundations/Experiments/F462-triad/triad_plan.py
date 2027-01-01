"""Verify changes in fixed blocks of three groups of three sites."""

from dataclasses import dataclass, field
from itertools import product


# Site IDs relative to a nine-site block in A, B, C order.
_PAIRS = ((0, 3), (4, 6), (1, 7))
_READS = ((2, 5), (1, 5), (2, 4), (1, 4),
          (0, 8), (0, 1), (0, 4), (0, 1))


def _table():
    lookup = {}
    for marks in product(range(3), repeat=3):
        bits = tuple(int(i % 3 == marks[i // 3]) for i in range(9))
        code = sum((bits[a] ^ bits[b]) << (2 - j)
                   for j, (a, b) in enumerate(_PAIRS))
        key = code, tuple(bits[x] for x in _READS[code])
        if key in lookup:
            raise RuntimeError("ambiguous verification table")
        lookup[key] = bits
    return lookup


_LOOKUP = _table()


def _check(bits, n):
    if (type(bits) is not tuple or len(bits) != n
            or any(type(x) is not int or x not in (0, 1) for x in bits)):
        raise ValueError("expected one integer bit per read")


@dataclass(frozen=True)
class TriadPlan:
    """Plan reads for one stable snapshot with exact counts per three sites.

    Supply the raw site XORs for pairs, then individual bits for sites().
    IDs are zero based and group g owns sites 3*g through 3*g+2.
    """

    counts: tuple[int, ...]
    pairs: tuple[tuple[int, int], ...] = field(init=False)

    def __post_init__(self):
        if (type(self.counts) is not tuple
                or any(type(x) is not int or not 0 <= x <= 3 for x in self.counts)):
            raise ValueError("expected a tuple of counts between zero and three")
        pairs = tuple((start+a, start+b)
                      for start, size, full in self._blocks() if full
                      for a, b in _PAIRS)
        object.__setattr__(self, "pairs", pairs)

    def _blocks(self):
        for g in range(0, len(self.counts), 3):
            counts = self.counts[g:g+3]
            yield 3*g, 3*len(counts), len(counts) == 3 and all(c in (1, 2) for c in counts)

    def _majority(self, site):
        return self.counts[site // 3] // 2

    def _requests(self, parities):
        _check(parities, len(self.pairs))
        responses = iter(parities)
        for start, size, full in self._blocks():
            if full:
                # Convert raw XORs to XORs of the two minority indicators.
                code = 0
                for a, b in _PAIRS:
                    bit = next(responses) ^ self._majority(start+a) ^ self._majority(start+b)
                    code = 2*code + bit
                yield start, code, tuple(start+x for x in _READS[code])
            else:
                for i in range(start, start+size, 3):
                    if self.counts[i // 3] in (1, 2):
                        yield i, None, (i, i+1)

    def sites(self, parities):
        """Return all second-batch site IDs in reply order."""
        return tuple(x for _, _, ids in self._requests(parities) for x in ids)

    def decode(self, parities, replies):
        """Return all site bits in order, rejecting impossible transcripts."""
        requests = tuple(self._requests(parities))
        _check(replies, 2*len(requests))
        result = [c // 2 for c in self.counts for _ in range(3)]
        for j, (start, code, ids) in enumerate(requests):
            bits = replies[2*j:2*j+2]
            if code is None:
                last = self.counts[start // 3] - sum(bits)
                if last not in (0, 1):
                    raise ValueError("inconsistent direct reads")
                result[start:start+3] = (*bits, last)
            else:
                minority = tuple(bit ^ self._majority(x) for bit, x in zip(bits, ids))
                marks = _LOOKUP.get((code, minority))
                if marks is None:
                    raise ValueError("inconsistent triangle reads")
                for offset, mark in enumerate(marks):
                    result[start+offset] ^= mark
        return tuple(result)
