"""When do sampled snapshot comparisons determine every feasible explanation?"""

from dataclasses import dataclass

from change_point import _validate


@dataclass(frozen=True)
class Witness:
    pair: tuple[int, int]
    required: int
    fixed_support: tuple[int, ...]
    free_support: tuple[int, ...]


@dataclass(frozen=True)
class Finding:
    status: str
    witness: Witness | None = None


def _anchors(history, anchors):
    _validate(history, ())
    if (type(anchors) is not tuple or not anchors
            or any(type(i) is not int or not 0 <= i < len(history) for i in anchors)
            or len(set(anchors)) != len(anchors)):
        raise ValueError("expected distinct in-range anchor indices")


def _edges(n, anchors):
    seen = set()
    for i in anchors:
        for j in range(n):
            if i != j and j not in seen:
                yield min(i, j), max(i, j)
        seen.add(i)


def request(history, anchors):
    """Return ordered pairs of full IDs, in the order required by verify."""
    _anchors(history, anchors)
    return tuple((history[i], history[j]) for i, j in _edges(len(history), anchors))


def _conflict(table, colors, root, bad, labels):
    # Colors measure differences from one surviving anchor. A bit
    # can grow outward on one side of the anchor only.
    for (a, z), flags in table.items():
        if a not in bad and z not in bad and flags != colors[a] ^ colors[z]:
            return a, z
    kept = [i for i in range(len(colors)) if i not in bad]
    for a, z in zip(kept, kept[1:]):
        near, far = (z, a) if z <= root else (a, z)
        if colors[near] & ~colors[far]:
            return a, z
    a, z = kept[0], kept[-1]
    if colors[a] & colors[z]:
        return a, z
    if a == 0 and z == len(colors)-1 and (colors[a] ^ colors[z]).bit_count() != labels:
        return a, z
    return None


def _leaves(n, anchors, table, labels, faults):
    for rank, root in enumerate(anchors[:faults+1]):
        colors = [0 if i == root else table[min(i, root), max(i, root)]
                  for i in range(n)]
        stack = [frozenset(anchors[:rank])]
        while stack:
            bad = stack.pop()
            pair = _conflict(table, colors, root, bad, labels)
            if pair is None:
                yield bad, colors
            elif len(bad) < faults:
                for i in pair:
                    if i != root:
                        stack.append(bad | {i})


def _difference(fixed, free):
    healthy, support, colors = fixed
    others, suspect, _ = free
    if len(healthy) >= 2 and healthy - others:
        i = min(healthy - others)
        j = min(healthy - {i})
        return Witness((min(i, j), max(i, j)), colors[i] ^ colors[j],
                       tuple(sorted(support)), tuple(sorted(suspect)))
    return None


def verify(history, anchors, answers, *, labels, faults, max_work):
    """Check the full joint hypothesis set under the promise in ANCHOR_AUDIT.md."""
    _anchors(history, anchors)
    n, r = len(history), len(anchors)
    if (type(labels) is not int or labels < 1 or type(faults) is not int
            or not 0 <= faults < n or r < min(n, 2*faults+1)):
        raise ValueError("invalid label count, fault budget or anchor coverage")
    count = r*n - r*(r+1)//2
    if (type(max_work) is not int or max_work < 1 or faults >= max_work.bit_length()
            or ((1 << (faults+2)) - faults-3)*(count + 3*n + 2) > max_work):
        raise ValueError("branch allowance exceeded")
    if (type(answers) is not tuple or len(answers) != count
            or any(type(x) is not int or x < 0 or x.bit_length() > labels for x in answers)):
        raise ValueError("expected a difference mask per requested pair")
    table = dict(zip(_edges(n, anchors), answers))
    outside = set(range(n)).difference(anchors)
    first = None
    for bad, colors in _leaves(n, anchors, table, labels, faults):
        healthy = outside - bad
        current = healthy, bad, colors
        if len(bad) < faults and len(healthy) >= 2:
            # Every superset within budget also works. Include this case
            # even if the minimum support is unique.
            i = min(healthy)
            return Finding("open", _difference(current, (healthy - {i}, bad | {i}, colors)))
        if first is None:
            first = current
        else:
            proof = _difference(first, current) or _difference(current, first)
            if proof is not None:
                return Finding("open", proof)
    return Finding("complete" if first is not None else "inconsistent")
