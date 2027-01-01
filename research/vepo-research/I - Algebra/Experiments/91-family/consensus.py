"""Compose independent Boolean layouts, or isolate two incompatible inputs."""

from dataclasses import dataclass

from refine import join, meet, normal, refine


@dataclass(frozen=True)
class Conflict:
    left: int
    right: int


@dataclass(frozen=True)
class Hub:
    schema: tuple
    maps: tuple
    upper: bool


def consensus(plans, *, upper=False, work=None):
    """Return maps from a common lower (or to a common upper), or Conflict."""
    items = tuple(tuple(map(tuple, p)) for p in plans)
    if not items:
        raise ValueError('expected at least one schema')
    merge = join if upper else meet

    def try_merge(x, y):
        if work is not None:
            work['bounds'] += 1
        return merge(x, y)

    result = normal(items[0])
    for i, plan in enumerate(items[1:], 1):
        result = try_merge(result, plan)
        if result is None:
            for j in range(i):
                if try_merge(items[j], plan) is None:
                    return Conflict(j, i)
            raise AssertionError('incompatibility without pair')
    maps = tuple(refine(p, result) if upper else refine(result, p) for p in items)
    return Hub(result, maps, upper)


def pullback(transport, data, *, work=None):
    """Unique preimage tuple or None if copies in the supplied data disagree."""
    if len(data) != transport.output_size:
        raise ValueError('payload size')
    values = [None] * transport.size
    seen = bytearray(transport.size)
    for a, b, w in transport.pieces:
        for offset in range(w):
            i = a + offset
            v = data[b + offset]
            if seen[i]:
                if work is not None:
                    work['copy_checks'] += 1
                if values[i] != v:
                    return None
            else:
                seen[i] = 1
                values[i] = v
    assert all(seen)
    return tuple(values)


def common_payload(hub, fillings, *, work=None):
    """Return a witnessing hub payload for exact agreement, else None."""
    fillings = tuple(fillings)
    if len(fillings) != len(hub.maps):
        raise ValueError('payload count')
    reference = None
    for t, v in zip(hub.maps, fillings):
        payload = t.apply(v) if hub.upper else pullback(t, v, work=work)
        if payload is None:
            return None
        if reference is None:
            reference = payload
        else:
            if work is not None:
                work['equalities'] += 1
            if reference != payload:
                return None
    return reference
