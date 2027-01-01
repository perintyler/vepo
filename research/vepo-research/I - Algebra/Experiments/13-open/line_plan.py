"""Normalize an ordered history of anchored splices on an unknown named file.

Old names are (0, k) for arbitrary nonnegative integers k in any order.
Positive job labels are unique. Only edits with two retained neighbors are
supported. None means that no admissible input can execute this history.
"""
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass
from itertools import pairwise

from line_order import END, START, Hunk, Link, Token

type Word = tuple[tuple[Token, bytes], ...]
type Job = tuple[int, Sequence[Hunk]]


def _runs(links: frozenset[Link]) -> list[tuple[Token, ...]] | None:
    successor = dict(links)
    tails = set(successor.values())
    if len(successor) != len(links) or len(tails) != len(links):
        return None
    if END in successor or START in tails:
        return None
    runs = []
    used = 0
    for first in sorted(successor.keys() - tails):
        path = [first]
        while path[-1] in successor:
            path.append(successor[path[-1]])
        if first == START and path[-1] == END and len(path) != len(links) + 1:
            return None
        used += len(path) - 1
        runs.append(tuple(path))
    return runs if used == len(links) else None


@dataclass(frozen=True)
class Patch:
    """A normal form returned by compile_history, with all checked links."""
    required: frozenset[Link]
    outgoing: frozenset[Link]
    payload: Word

    def splices(self) -> Iterator[tuple[tuple[Token, ...], Word]]:
        """Yield old paths including anchors and fresh interiors to install together.

        Check the full required set even when there are no splices.
        """
        after = {path[0]: path for path in _runs(self.outgoing)}
        values = dict(self.payload)
        for old in _runs(self.required):
            new = after[old[0]]
            common = set(old).intersection(new)
            i = j = 0
            for x, token in enumerate(old[1:], 1):
                if token in common:
                    y = new.index(token, j + 1)
                    if x != i + 1 or y != j + 1:
                        yield old[i:x+1], tuple((t, values[t]) for t in new[j+1:y])
                    i, j = x, y

    def apply(self, word: Word) -> Word | None:
        """Apply atomically to an ordered tuple of old (name, payload) pairs."""
        data = dict(word)
        if len(data) != len(word) or any(j != 0 or i < 0 for j, i in data):
            raise ValueError("expected distinct old names")
        links = set(pairwise((START, *data, END)))
        if not self.required <= links:
            return None
        successor = dict((links - self.required) | self.outgoing)
        data.update(self.payload)
        result = []
        name = successor[START]
        while name != END:
            result.append((name, data[name]))
            name = successor[name]
        return tuple(result)


def compile_history(jobs: Iterable[Job]) -> Patch | None:
    """Compile without reading an initial file. Assume immutable byte payloads."""
    required: set[Link] = set()
    outgoing: set[Link] = set()
    values: dict[Token, bytes] = {}
    seen = set()
    for job, hunks in jobs:
        if job <= 0 or job in seen:
            raise ValueError("expected distinct positive job labels")
        seen.add(job)
        reads: set[Link] = set()
        killed: set[Link] = set()
        made: set[Link] = set()
        index = 0
        for h in hunks:
            reads.update(pairwise(h.span))
            if h.lo == h.hi and not h.payload:
                continue
            for link in pairwise(h.span[h.lo-1:h.hi+1]):
                if link in killed:
                    return None
                killed.add(link)
            last = h.span[h.lo-1]
            for line in h.payload:
                name = job, index
                index += 1
                values[name] = line
                made.add((last, name))
                last = name
            made.add((last, h.span[h.hi]))

        # A missing link must have survived from the initial input. A checked
        # link absent from outgoing was consumed, so cannot be supplied twice.
        extra = reads - outgoing
        if extra & required:
            return None
        if any(t not in (START, END) and (t[0] != 0 or t[1] < 0)
               for link in extra for t in link):
            return None
        required.update(extra)
        outgoing.update(extra)
        outgoing.difference_update(killed)
        outgoing.update(made)

    before, after = frozenset(required), frozenset(outgoing)
    if _runs(before) is None or _runs(after) is None:
        return None
    payload = tuple(sorted((a, values[a]) for a, _ in after if a in values))
    return Patch(before, after, payload)
