"""Split a frozen space of passing masks by rank. Pure, local planning only."""
from dataclasses import dataclass, field
from frontier import layers
from queries import _select, passing_prefixes


@dataclass(frozen=True)
class Space:
    # Exact ordered Delta IDs, target, verifier and environment identity.
    binding: tuple[str, ...]
    graph: tuple
    count: int
    _counts: tuple = field(repr=False, compare=False)


@dataclass(frozen=True)
class Cursor:
    space: Space
    next_rank: int
    stop: int


def freeze(binding, n, factors):
    """The caller supplies a complete, independently authenticated binding."""
    if not isinstance(binding, tuple) or len(binding) != n + 3 or not all(
        isinstance(x, str) and x for x in binding
    ):
        raise ValueError("supply target, verifier, environment and one ID per bit")
    graph = layers(n, factors)
    counts = passing_prefixes(graph)
    return Space(binding, graph, counts[-1].get(0, 0), counts)


def split(cursor, workers):
    """Partition the unconsumed suffix. Empty intervals are allowed."""
    if type(workers) is not int or workers < 1:
        raise ValueError("positive worker count required")
    _validate(cursor.space, cursor)
    start = cursor.next_rank
    size = cursor.stop - start
    bounds = [start + size * i // workers for i in range(workers + 1)]
    return tuple(Cursor(cursor.space, a, b) for a, b in zip(bounds, bounds[1:]))


def _validate(space, cursor):
    if cursor.space != space:
        raise ValueError("stale space")
    if (type(cursor.next_rank) is not int or type(cursor.stop) is not int
            or not 0 <= cursor.next_rank <= cursor.stop <= space.count):
        raise ValueError("invalid interval")


def take(space, cursor):
    """Return a mask and prospective successor. Persist only after verification."""
    _validate(space, cursor)
    if cursor.next_rank == cursor.stop:
        return None
    mask = _select(space.graph, space._counts, cursor.next_rank)
    if mask is None:
        raise ValueError("inconsistent count")
    return mask, Cursor(space, cursor.next_rank + 1, cursor.stop)
