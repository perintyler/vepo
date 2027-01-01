"""Shortest read-once fragment program for independent selective undo."""

from dataclasses import dataclass


def _reduce(records):
    """Retain all possible first matches. Newest entry first."""
    if len(records) <= 4:
        return records
    a, b, _ = records[0]
    keep = {0}
    for j, x in ((0, a), (1, b)):
        i = next((k for k, t in enumerate(records) if t[j] != x), None)
        if i is not None:
            keep.add(i)
            y = records[i][1-j]
            for k, t in enumerate(records):
                if t[j] != x and t[1-j] != y:
                    keep.add(k)
                    break
    return [records[k] for k in sorted(keep)]


class Frontier:
    """At most four prior records. Missing fields have distinct codes."""

    def __init__(self):
        self.records = []

    def latest(self, birth, death):
        return next((t for t in self.records if t[0] != death and t[1] != birth), None)

    def push(self, birth, death, index):
        self.records = _reduce([(birth, death, index)] + self.records)


@dataclass(frozen=True)
class Program:
    permissions: frozenset
    fragments: tuple

    def visible(self, undo=()):
        off = frozenset(undo)
        if not off <= self.permissions:
            raise ValueError("uncontracted undo")
        return tuple(i for b, d, ids in self.fragments
                     if b not in off and (d is None or d in off) for i in ids)


def compile_fragments(history, permissions):
    """Specialize an undo.History. Job numbers outside permissions stay active."""
    allowed = history._mask(permissions)
    groups = []
    recent = Frontier()
    for i, (b, d) in enumerate(history.atoms):
        if d is not None and d not in allowed:
            continue
        if b not in allowed:
            b = None
        # With nonnegative job numbers, -1 and -2 never exclude one another.
        row = -1 if b is None else b
        col = -2 if d is None else d
        found = recent.latest(row, col)
        if found is not None and found[:2] == (row, col):
            k = found[2]
            groups[k][2].append(i)
        else:
            k = len(groups)
            groups.append((b, d, [i]))
        recent.push(row, col, k)
    return Program(allowed, tuple((b, d, tuple(ids)) for b, d, ids in groups))
