"""Plan mutually exclusive writes for disjoint triples in an EditIndex."""

from typing import NamedTuple


class Probe(NamedTuple):
    """Ask whether either partner of site is in the union of these ranges."""

    site: int
    pools: tuple[range, ...]


def _ask(query, batch):
    if not batch:
        return ()
    answers = query(batch)
    if (type(answers) is not tuple or len(answers) != len(batch)
            or any(type(a) is not bool for a in answers)):
        raise ValueError("expected one Boolean per probe, in order")
    return answers


def _check_lanes(lanes):
    if (type(lanes) is not tuple or not lanes or len(lanes) % 3
            or any(type(c) is not int or not 0 <= c < 3 for c in lanes)
            or any(lanes.count(c) != len(lanes) // 3 for c in range(3))):
        raise ValueError("expected a balanced tuple of lanes 0, 1 and 2")


def triple_lanes(size, query, *, feedback=True):
    """Return lanes in site order for a fixed partition of range(size) into triples.

    query takes a tuple of Probe objects and returns a tuple of Booleans.
    With feedback, ask the tie-breaking questions only of sites that need them.
    The provider is trusted to answer from the same partition throughout.
    """
    if type(size) is not int or size <= 0 or size % 3:
        raise ValueError("expected a positive multiple of three")
    if type(feedback) is not bool:
        raise ValueError("feedback must be a Boolean")
    # The first site of each preference cannot have an earlier competitor.
    first = tuple(Probe(x, (range(x % 3, x, 3),)) for x in range(3, size))

    def tie(x):
        return Probe(x, (range(x + 3, size, 3), range((x + 2) % 3, size, 3)))

    if feedback:
        lost = _ask(query, first)
        second = tuple(tie(x) for x, yes in enumerate(lost, 3) if yes)
        answers = _ask(query, second)
    else:
        second = tuple(tie(x) for x in range(3, size))
        replies = _ask(query, first + second)
        lost, answers = replies[:len(first)], replies[len(first):]

    advance_one = {probe.site for probe, yes in zip(second, answers) if yes}
    lanes = [0, 1, 2]
    for x, yes in enumerate(lost, 3):
        offset = (1 if x in advance_one else 2) if yes else 0
        lanes.append((x + offset) % 3)
    result = tuple(lanes)
    _check_lanes(result)
    return result


def triple_slots(width, lanes):
    """Map balanced lanes into three groups of a width-sized EditIndex.

    Each group can use up to floor(width / 3) - 1 sites in this layout.
    The output tuple maps each dense site ID to its index slot.
    """
    if type(width) is not int or width < 6 or width % 2:
        raise ValueError("expected an even width of at least six")
    _check_lanes(lanes)
    degree = width // 3
    if len(lanes) // 3 >= degree:
        raise ValueError("not enough slots to keep parity addresses distinct")
    # Full groups L0, R1, L1 form a path. Omit both shared slots on the left.
    center = (width // 2 + 1) * degree
    pools = (iter(i for i in range(degree) if i != 1),
             iter(range(center, center + degree)),
             iter(range(degree + 1, 2 * degree)))
    return tuple(next(pools[c]) for c in lanes)
