"""Use all slots in three EditIndex groups for disjoint triple transactions."""

from itertools import product
from typing import NamedTuple

from triple_lanes import Probe, _ask, triple_lanes


class Placement(NamedTuple):
    lanes: tuple[int, ...]
    slots: tuple[int, ...]
    extra_probes: int


def _separate(x, y, lanes):
    # Two displaced sites in one triple must have the same preference.
    if x % 3 != y % 3:
        return lanes[x] != x % 3 and lanes[y] != y % 3
    # Of two sites with equal preference the later one cannot be a winner.
    later = max(x, y)
    return lanes[later] == later % 3


def _options(center, outer, lanes):
    # Each fixed preference in this sorted lane has one win/loss status.
    # A central winner may need an earlier loser, or vice versa.
    first = {y % 3: y for y in reversed(outer)}
    last = {y % 3: y for y in outer}
    witnesses = (*first.values(), *last.values())
    pairs = []
    for x in center:
        for y in witnesses:
            if _separate(x, y, lanes):
                pairs.append((x, y))
                break
        # Only two different central endpoints will ever be needed.
        if len(pairs) == 2:
            break
    return pairs + [(center[0], None), (center[1], None)]


def _paths(lanes, groups):
    for c in range(3):
        center = groups[c]
        left = groups[(c + 1) % 3]
        right = groups[(c + 2) % 3]
        for a, b in product(_options(center, left, lanes), _options(center, right, lanes)):
            if a[0] != b[0]:
                cost = int(a[1] is None) + int(b[1] is None)
                yield cost, center, left, right, a, b


def full_triples(width, query, *, feedback=True):
    """Plan exactly 3 * floor(width / 3) sites using the triple_lanes provider.

    The same hidden triples must govern lane queries and follow-up probes.
    feedback controls lane queries only. A final batch of up to two probes
    may be needed in either mode. Each returned slot is indexed by site ID.
    """
    if type(width) is not int or width < 6 or width % 2:
        raise ValueError("expected an even width of at least six")
    degree = width // 3
    lanes = triple_lanes(3 * degree, query, feedback=feedback)
    groups = [[], [], []]
    for x, lane in enumerate(lanes):
        groups[lane].append(x)

    cost, center, left, right, a, b = min(_paths(lanes, groups), key=lambda path: path[0])
    edges = ((a, left, 1), (b, right, 0))
    probes = tuple(Probe(x, (range(outer[0], outer[0] + 1),))
                   for (x, y), outer, _ in edges if y is None)
    answers = iter(_ask(query, probes))
    # R1 shares offset 1 with L0 and offset 0 with L1. Force a known
    # nonpartner into each shared pair, then fill all remaining positions.
    for (x, y), outer, j in edges:
        if y is None:
            y = outer[1] if next(answers) else outer[0]
        for row, site in ((center, x), (outer, y)):
            i = row.index(site)
            row[i], row[j] = row[j], row[i]

    slots = [0] * len(lanes)
    for group, row in ((0, left), (1, right), (width // 2 + 1, center)):
        for offset, site in enumerate(row):
            slots[site] = group * degree + offset
    return Placement(lanes, tuple(slots), cost)
