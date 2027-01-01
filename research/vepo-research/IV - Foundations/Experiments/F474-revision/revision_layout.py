"""A rolling layout for revisions that each introduce three distinct files."""

from dataclasses import dataclass
from itertools import combinations

from triad_plan import TriadPlan


# Logical rows of file IDs, grouped into cliques. In each row, paired files
# come first, in the order of the other rows of that clique.
_ROWS = {
    3: (((3, 6, 0), (1, 7, 4), (2, 5, 8)),),
    4: (((3, 6, 9), (1, 7, 10), (2, 5, 8), (0, 4, 11)),),
    5: (((0, 3, 6), (9, 1, 12), (10, 4, 13), (14, 7, 11)), ((2, 5, 8),)),
    8: (((0, 3, 6), (4, 1, 7), (2, 5, 9), (10, 12, 8)),
        ((11, 13, 15), (14, 18, 21), (16, 22, 19), (20, 17, 23))),
}

# New logical positions select from old positions extended by the new IDs.
# First maximize retained file owners, then retained parity pairs.
_MOVE = {
    3: ((0, 1, 2, 3), tuple(range(12))),
    4: ((0, 4, 3, 1, 2),
        (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 10, 12, 13, 14)),
    5: ((0, 4, 5, 2, 3, 1),
        (0, 2, 1, 3, 5, 4, 6, 8, 7, 10, 11, 9, 13, 14, 12, 15, 16, 17)),
    7: ((0, 2, 1, 6, 5, 3, 4, 7),
        (0, 2, 1, 3, 5, 4, 6, 8, 7, 10, 9, 11, 13, 14, 12, 17, 16, 15, 18, 19, 20, 21, 22, 23)),
    8: ((0, 2, 1, 3, 8, 4, 6, 5, 7),
        (0, 2, 1, 3, 5, 4, 6, 8, 7, 10, 9, 11, 12, 14, 13, 17, 16, 15, 19, 18, 20, 22, 21, 23, 24, 25, 26)),
}


def _prefix(n):
    return n - (0, 4, 5 if n == 5 else 8)[n % 3]


class RevisionLayout:
    """Start at three events with file IDs 0 through 8. Append in order."""

    def __init__(self):
        self._groups = list(range(3))
        self._files = list(range(9))

    def append(self):
        """Assign three new file IDs and return the first affected event index."""
        n = len(self._groups)
        start = min(_prefix(n), _prefix(n+1))
        rows, files = _MOVE[n-start]
        self._groups.append(n)
        self._files.extend(range(3*n, 3*n+3))
        self._groups[start:] = [self._groups[start+i] for i in rows]
        self._files[3*start:] = [self._files[3*start+i] for i in files]
        return start

    def snapshot(self):
        """Materialize immutable count records and paired addresses."""
        n = len(self._groups)
        groups = [None] * n
        blocks = []
        start = 0
        while start < n:
            length = 3 if start < _prefix(n) else n-start
            offset = 3*start
            for block in _ROWS[length]:
                ids = tuple(self._groups[start:start+len(block)])
                blocks.append(ids)
                for g, row in zip(ids, block):
                    groups[g] = tuple(self._files[offset+x] for x in row)
                start += len(block)
        return _Snapshot(tuple(groups), tuple(blocks))


def _pair(a, b):
    return (a, b) if a < b else (b, a)


@dataclass(frozen=True)
class _Snapshot:
    groups: tuple
    blocks: tuple

    @property
    def pairs(self):
        """All maintained addresses in this snapshot, as canonical file pairs."""
        return tuple(_pair(self.groups[block[i]][j-1], self.groups[block[j]][i])
                     for block in self.blocks for i, j in combinations(range(len(block)), 2))

    def plan(self, counts):
        """Take exact counts in physical group ID order."""
        if (type(counts) is not tuple or len(counts) != len(self.groups)
                or any(type(c) is not int or not 0 <= c <= 3 for c in counts)):
            raise ValueError("expected one count from zero through three per group")
        parts = []
        for block in self.blocks:
            active = [g for g in block if counts[g] in (1, 2)]
            if len(active) >= 3:
                a, b, c = active[:3]
                files = []
                # C's two peers must be in B,A order for TriadPlan.
                for g, u, v in ((a, b, c), (b, a, c), (c, b, a)):
                    row = self.groups[g]
                    peers = [h for h in block if h != g]
                    x, y = row[peers.index(u)], row[peers.index(v)]
                    files.extend((x, y, next(z for z in row if z != x and z != y)))
                parts.append((tuple(files), TriadPlan((counts[a], counts[b], counts[c]))))
                active = active[3:]
            for g in active:
                parts.append((self.groups[g], TriadPlan((counts[g],))))
        return _Reads(tuple(parts), self.groups, counts)


@dataclass(frozen=True)
class _Reads:
    parts: tuple
    groups: tuple
    counts: tuple

    @property
    def pairs(self):
        return tuple(_pair(files[i], files[j]) for files, plan in self.parts
                     for i, j in plan.pairs)

    def _requests(self, parities):
        if type(parities) is not tuple or len(parities) != len(self.pairs):
            raise ValueError("expected one XOR bit per requested pair")
        pos = 0
        for files, plan in self.parts:
            bits = parities[pos:pos+len(plan.pairs)]
            pos += len(bits)
            yield files, plan, bits, plan.sites(bits)

    def sites(self, parities):
        return tuple(files[i] for files, _, _, ids in self._requests(parities) for i in ids)

    def decode(self, parities, replies):
        """Return a tuple of change bits in file ID order."""
        if type(replies) is not tuple:
            raise ValueError("expected a tuple of direct reads")
        out = [0] * (3*len(self.groups))
        for g, row in enumerate(self.groups):
            if self.counts[g] == 3:
                for x in row:
                    out[x] = 1
        pos = 0
        for files, plan, bits, ids in self._requests(parities):
            state = plan.decode(bits, replies[pos:pos+len(ids)])
            pos += len(ids)
            for x, value in zip(files, state):
                out[x] = value
        if pos != len(replies):
            raise ValueError("unexpected direct reads")
        return tuple(out)
