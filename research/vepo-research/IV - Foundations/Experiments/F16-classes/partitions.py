"""Construct saturated fixed batches under a certified diagnostic partition."""
from functools import reduce
from operator import or_


def saturated(bits, sizes):
    """One path code per class member. Return None if saturation is impossible."""
    sizes = tuple(sizes)
    if (type(bits) is not int or bits < 3 or
            any(type(n) is not int or n < 1 for n in sizes) or sum(sizes) != (1 << bits)-2):
        raise ValueError("expected positive class sizes filling the proper nonempty words")
    top = (1 << bits) - 1
    groups = [[] for _ in sizes]
    single = [i for i, n in enumerate(sizes) if n == 1]
    others = [i for i, n in enumerate(sizes) if n > 1]
    s = len(single)
    pairs = top // 2
    if s > bits or len(others) > pairs - s + s // bits:
        return None
    for j, i in enumerate(single):
        groups[i].append(top ^ (1 << j))
    if len(others) > pairs - s:
        # Internal vertices form a path. Leaves fill unused degrees.
        internal = [i for i in others if sizes[i] >= 3]
        cursor = 0
        for j, i in enumerate(internal):
            if j:
                groups[i].append((1 << cursor) - 1)
            right = j + 1 < len(internal)
            leaves = sizes[i] - bool(j) - right
            groups[i].extend(1 << k for k in range(cursor, cursor + leaves))
            cursor += leaves
            if right:
                groups[i].append(top ^ ((1 << cursor) - 1))
        if cursor != bits:
            raise RuntimeError("incorrect leaf count")
    used = {x for group in groups for x in group}
    available = (x for x in range(1, pairs+1) if x not in used and top ^ x not in used)
    for i in others:
        if not groups[i]:
            x = next(available)
            groups[i].extend((x, top ^ x))
    used = {x for group in groups for x in group}
    spare = (x for x in range(1, top) if x not in used)
    for i, n in enumerate(sizes):
        groups[i].extend(next(spare) for _ in range(n - len(groups[i])))
    return tuple(map(tuple, groups))


def recover(groups, observe):
    """Return lost word, inferred labels and directly observed path IDs.

    IDs are nonzero mask words. A callback returns None on atomic erasure
    or a complete dictionary of binary labels. Requires at most one stable
    unavailable path and externally certified class equivalences.
    """
    owner = {x: i for i, group in enumerate(groups) for x in group}
    width = reduce(or_, owner, 0).bit_length()
    if (width < 3 or set(owner) != set(range(1, (1 << width)-1)) or
            sum(map(len, groups)) != len(owner) or any(not g for g in groups)):
        raise ValueError("invalid path codes")
    lost = 0
    labels, observed = {}, set()
    for j in range(width):
        query = tuple(x for x in owner if (x >> j) & 1)
        reply = observe(query)
        if reply is None:
            lost |= 1 << j
            continue
        if not isinstance(reply, dict) or reply.keys() != set(query):
            raise ValueError("incomplete receipt")
        for x, bit in reply.items():
            if type(bit) is not int or bit not in (0, 1) or labels.setdefault(owner[x], bit) != bit:
                raise ValueError("invalid or inconsistent diagnostic")
            observed.add(x)
    if lost and lost not in owner:
        raise ValueError("impossible erasures")
    if any(owner[x] not in labels for x in owner if x != lost):
        raise ValueError("unobserved required class")
    return lost, {x: labels[i] for x, i in owner.items() if x != lost}, frozenset(observed)
