"""Compile a chronological stream of guarded line edits into job prerequisites.

Identity is local to one file. (job, offset) names a permanent token. The
payload may be arbitrary bytes. Context is checked by name, even on duplicates.
The engine retains live tokens and their readers, without a deleted-line index.
"""
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field
from itertools import pairwise

type Token = tuple[int, int]
type Link = tuple[Token, Token]
START: Token = (-1, 0)
END: Token = (-1, 1)


@dataclass(frozen=True)
class Hunk:
    """Check the entire span, replace span[lo:hi], retaining both neighbors.

    A zero-width replacement with no payload is a read-only check.
    Distinct hunks in one job may share context and retained boundary tokens.
    """
    span: tuple[Token, ...]
    lo: int
    hi: int
    payload: tuple[bytes, ...] = ()

    def __post_init__(self):
        if not 0 < self.lo <= self.hi < len(self.span):
            raise ValueError("both retained neighbors are required")
        if any(not isinstance(line, bytes) for line in self.payload):
            raise TypeError("expected byte strings")


@dataclass
class _Version:
    writer: int
    readers: set[int] = field(default_factory=set)


class File:
    """One file lifetime. Job numbers must be distinct nonnegative integers.

    Construct in source order to infer constraints. Replay the same packets
    in any topological order on a fresh File to check a proposed schedule.
    """

    def __init__(self, creator: int, payload: Sequence[bytes]):
        if creator < 0 or any(not isinstance(line, bytes) for line in payload):
            raise ValueError("invalid file creation")
        self.creator = creator
        self._seen = {creator}
        self._lines = {(creator, i): line for i, line in enumerate(payload)}
        self._links = {pair: _Version(creator) for pair in pairwise((START, *self._lines, END))}

    def items(self) -> Iterator[tuple[Token, bytes]]:
        """Materialize the successor index only when enumerating the file."""
        successor = dict(self._links.keys())
        token = successor[START]
        while token != END:
            yield token, self._lines[token]
            token = successor[token]

    def read(self) -> bytes:
        return b''.join(data for _, data in self.items())

    def apply(self, job: int, hunks: Sequence[Hunk]) -> frozenset[int]:
        """Check one pre-state, then install all hunks. Return direct predecessors.

        A failed guard raises ValueError before changing payload or dependencies.
        New lines are numbered from zero across the supplied hunks in list order.
        """
        if job < 0 or job in self._seen:
            raise ValueError("invalid or reused job")
        read: set[Link] = set()
        killed: set[Link] = set()
        born: set[Link] = set()
        removed: list[Token] = []
        new: dict[Token, bytes] = {}
        for hunk in hunks:
            span, lo, hi = hunk.span, hunk.lo, hunk.hi
            read.update(pairwise(span))
            if lo == hi and not hunk.payload:
                continue
            for link in pairwise(span[lo-1:hi+1]):
                if link in killed:
                    raise ValueError("overlapping replacements")
                killed.add(link)
            removed.extend(span[lo:hi])
            last = span[lo-1]
            for data in hunk.payload:
                token = (job, len(new))
                new[token] = data
                born.add((last, token))
                last = token
            born.add((last, span[hi]))
        if any(link not in self._links for link in read):
            raise ValueError("named line guard failed")

        deps = {self.creator}
        for link in read:
            version = self._links[link]
            deps.add(version.writer)
            if link in killed:
                deps.update(version.readers)
            else:
                version.readers.add(job)
        for link in killed:
            del self._links[link]
        for link in born:
            self._links[link] = _Version(job)
        for token in removed:
            del self._lines[token]
        self._lines.update(new)
        self._seen.add(job)
        return frozenset(deps)
