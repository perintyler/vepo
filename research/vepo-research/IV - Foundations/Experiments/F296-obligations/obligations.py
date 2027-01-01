"""Generate bounded-window compatibility instances from proposal groups."""

from dataclasses import dataclass


CHAINS = "ABCMDFG"
SPAN = 14
_TAIL = "CMDFG"
_LEFT = "ABCMDGF"
_RIGHT = "GABCMDF"
_CHANGE = ("CABMDGF", "MABCDGF", "DABCMGF", "FABCDMG")
_LINKS = ("AB", "BA", "AC", "BC", "CM", "MD", "DF")


def _word(size, absent):
    # The fourth changed block has F first instead of seventh.
    heads = [_LEFT] * (absent + 1) + list(_CHANGE) + [_RIGHT] * (size + 2 - absent)
    return "".join(head + _TAIL for head in heads)


def _mask(ids, size):
    if type(ids) is not tuple or len(ids) > size:
        raise ValueError("expected a tuple of distinct proposal indices")
    mask = 0
    for i in ids:
        if type(i) is not int or not 0 <= i < size or mask & (1 << i):
            raise ValueError("invalid or repeated proposal index")
        mask |= 1 << i
    return mask


@dataclass(frozen=True)
class Outcome:
    word: str | None
    conflict: tuple[int, ...] | None


class Obligations:
    """A selection fails if it hits every group of any one clause."""

    def __init__(self, size, clauses):
        if type(size) is not int or not 1 <= size <= 128:
            raise ValueError("expected 1..128 proposals")
        if type(clauses) is not tuple or len(clauses) > 256:
            raise ValueError("expected up to 256 clauses")
        masks = []
        groups = entries = 0
        for clause in clauses:
            if type(clause) is not tuple or not clause:
                raise ValueError("each clause needs at least one group")
            groups += len(clause)
            if groups > 512:
                raise ValueError("at most 512 groups")
            row = tuple(_mask(g, size) for g in clause)
            if not all(row):
                raise ValueError("each group needs at least one proposal")
            entries += sum(g.bit_count() for g in row)
            if entries > 4096:
                raise ValueError("at most 4096 proposal occurrences")
            masks.append(row)
        self.size = size
        self._clauses = tuple(masks)
        self._expand()

    def _expand(self):
        fixed = set()
        requests = [[] for _ in range(self.size)]
        failures = {}
        counts = [0] * len(CHAINS)
        # Each private two-pin segment has one permanently absent request.
        private = tuple((1 << i, 0) for i in range(self.size))
        for row in self._clauses + private:
            size = max(2, len(row))
            blocks = size + 7
            first = []
            # Use a reference order missing the first variable pin. All
            # designated pins are taken before slot seven of a normal block.
            reference = _word(size, 0)
            for block in range(blocks):
                actions = {}
                first.append(actions)
                for slot, c in enumerate(reference[12 * block:12 * block + 12], 1):
                    i = CHAINS.index(c)
                    if slot <= 7:
                        actions[c] = ((c, counts[i] + 1), tuple(counts))
                    counts[i] += 1
                    if slot in (7, 12) or (block in (0, blocks - 2) and slot < 7):
                        fixed.add(tuple(counts))
                    if slot == 7:
                        # The optional cut contains every first action except F.
                        pin = counts.copy()
                        pin[CHAINS.index("F")] -= 1
                j = block - 4
                if 0 <= j < len(row):
                    for i in range(self.size):
                        if row[j] & (1 << i):
                            requests[i].append(tuple(pin))
                else:
                    fixed.add(tuple(pin))

            for before, after in zip(first, first[1:]):
                for u, v in _LINKS:
                    x, prefix = before[u]
                    y, _ = after[v]
                    # In the reference, x is the earliest omission and y
                    # the latest inclusion. Hence each query is distinct.
                    probe = list(prefix)
                    probe[CHAINS.index(v)] = y[1]
                    failures[tuple(probe)] = (x, y)
        self.lengths = tuple(counts)
        self.fixed = tuple(sorted(fixed, key=sum))
        self.requests = tuple(map(tuple, requests))
        self.failures = tuple(failures.items())

    def solve(self, selected):
        """Return a witness order or an inclusion-minimal incompatible subset."""
        mask = _mask(selected, self.size)

        def fails(bits):
            return any(all(bits & group for group in row) for row in self._clauses)

        if fails(mask):
            # A smaller conflict can come from another clause.
            for i in sorted(selected, reverse=True):
                if fails(mask ^ (1 << i)):
                    mask ^= 1 << i
            return Outcome(None, tuple(i for i in range(self.size) if mask & (1 << i)))

        parts = []
        for row in self._clauses:
            absent = next(j for j, group in enumerate(row) if not mask & group)
            parts.append(_word(max(2, len(row)), absent))
        for i in range(self.size):
            parts.append(_word(2, int(bool(mask & (1 << i)))))
        return Outcome("".join(parts), None)

    def accepts(self, selected, word):
        """Check the expanded evidence directly, independently of the clauses."""
        _mask(selected, self.size)
        if type(word) is not str or len(word) != sum(self.lengths):
            return False
        needed = set(self.fixed)
        for i in selected:
            needed.update(self.requests[i])
        counts = [0] * len(CHAINS)
        last = [0] * len(CHAINS)
        positions = {}
        for t, c in enumerate(word, 1):
            if c not in CHAINS:
                return False
            i = CHAINS.index(c)
            if t - last[i] > SPAN:
                return False
            last[i] = t
            counts[i] += 1
            positions[c, counts[i]] = t
            needed.discard(tuple(counts))
        if needed or tuple(counts) != self.lengths or min(last) <= len(word) - SPAN:
            return False
        for probe, (x, y) in self.failures:
            if probe[CHAINS.index(x[0])] >= x[1] or probe[CHAINS.index(y[0])] < y[1]:
                return False
            if not 1 <= positions[y] - positions[x] <= SPAN:
                return False
        return True
