"""Compile an inverse for the exact byte maps produced by line_edits.Family."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class _Choice:
    bit: int
    old: bytes
    new: bytes
    probe: int | None


def _choice(bit, old, new, last):
    # Each word includes the following fixed gap. A final proper prefix
    # is distinguished by remaining length, using EOF as a sentinel.
    for i, (x, y) in enumerate(zip(old, new)):
        if x != y:
            return _Choice(bit, old, new, i)
    if last and len(old) != len(new):
        return _Choice(bit, old, new, None)
    raise ValueError("uncertified choice boundary")


def _compile(rows):
    prefix = bytearray()
    choices = []
    pos = 0
    while pos < len(rows) and rows[pos][0] == 0:
        prefix.extend(rows[pos][1])
        pos += 1
    while pos < len(rows):
        guard, old = rows[pos]
        if guard >= 0 or pos + 1 == len(rows) or rows[pos + 1][0] != -guard:
            raise ValueError("expected paired alternatives")
        new = rows[pos + 1][1]
        pos += 2
        gap = bytearray()
        while pos < len(rows) and rows[pos][0] == 0:
            gap.extend(rows[pos][1])
            pos += 1
        choices.append(_choice(-guard, old + gap, new + gap, pos == len(rows)))
    return bytes(prefix), tuple(choices)


class Decoder:
    """Certified inverse for independent hunk choices before clause filtering.

    Constructor rejects malformed or locally uncertifiable families. No parser
    behavior, actual edit history or source availability is inferred.
    """

    def __init__(self, family):
        paths = {}
        seen = set()
        n = len(family.gains)
        for path, guard, records in family.blocks:
            if type(guard) is not int or abs(guard) > n:
                raise ValueError("invalid edit index")
            if guard > 0:
                if guard in seen:
                    raise ValueError("repeated edit index")
                seen.add(guard)
            paths.setdefault(path, []).append((guard, b"".join(records)))
        if len(seen) != n:
            raise ValueError("unaccounted edit index")
        self._paths = {path: _compile(rows) for path, rows in paths.items()}
        self.probes = sum(c.probe is not None for _, row in self._paths.values() for c in row)
        self.count = 1 << n

    def decode(self, snapshot):
        """Return its unique mask or raise ValueError for a nonmember.

        As in Family.materialize an empty file is represented by an absent key.
        """
        if any(p not in self._paths or type(x) is not bytes or not x for p, x in snapshot.items()):
            raise ValueError("unexpected file or invalid byte map")
        return self._read(snapshot, True)

    def read_promised(self, snapshot):
        """Read one byte or length per choice given a known member.

        No membership validation. Outside the promise this can silently yield
        a wrong mask or raise an exception. Never use as a validation gate.
        """
        return self._read(snapshot, False)

    def _read(self, snapshot, check):
        answer = 0
        for path, (prefix, choices) in self._paths.items():
            data = snapshot.get(path, b"")
            if check and not data.startswith(prefix):
                raise ValueError("wrong prefix")
            pos = len(prefix)
            for c in choices:
                if c.probe is None:
                    selected = len(data) - pos == len(c.new)
                elif pos + c.probe >= len(data):
                    raise ValueError("short member")
                else:
                    selected = data[pos + c.probe] == c.new[c.probe]
                word = c.new if selected else c.old
                if check and not data.startswith(word, pos):
                    raise ValueError("wrong edit or gap")
                pos += len(word)
                if selected:
                    answer |= 1 << (c.bit - 1)
            if check and pos != len(data):
                raise ValueError("wrong length")
        return answer
