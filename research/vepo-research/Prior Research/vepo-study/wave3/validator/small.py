"""Exhaustive reference results and deterministic small inputs for E through L."""

from itertools import product
from random import Random


def _passing_choices(n, factors, weights, origin):
    for bits in product((0, 1), repeat=n):
        for scope, table in factors:
            index = sum(bits[bit] * (2 ** place) for place, bit in enumerate(scope))
            if table[index] != "P":
                break
        else:
            mask = sum(value * (2 ** bit) for bit, value in enumerate(bits))
            utility = sum(weight for value, weight in zip(bits, weights) if value)
            distance = sum(value != ((origin >> bit) & 1) for bit, value in enumerate(bits))
            yield mask, bits, utility, distance


def _expected(n, factors, weights, origin):
    passing = sorted(_passing_choices(n, factors, weights, origin))
    masks_by_quality = sorted(passing, key=lambda row: (-row[2], row[0]))

    distance_counts = [0] * (n + 1)
    best_at_distance = [None] * (n + 1)
    best_opposite = [None] * n
    pair_counts = [[0] * n for _ in range(n)]

    for mask, bits, utility, distance in masks_by_quality:
        distance_counts[distance] += 1
        if best_at_distance[distance] is None:
            best_at_distance[distance] = mask
        for i, bit in enumerate(bits):
            if best_opposite[i] is None and bit != ((origin >> i) & 1):
                best_opposite[i] = utility
        selected = [i for i, bit in enumerate(bits) if bit]
        for i in selected:
            for j in selected:
                pair_counts[i][j] += 1

    return {
        "E": passing[origin][0] if origin < len(passing) else None,
        "F": sum(mask < origin for mask, _, _, _ in passing),
        "G": tuple(distance_counts),
        "H": tuple(row[0] for row in masks_by_quality[:5]),
        "I": tuple(best_opposite),
        "J": tuple(tuple(row) for row in pair_counts),
        "K": tuple(best_at_distance),
        "L": (
            sum(row[2] for row in passing),
            sum(row[2] ** 2 for row in passing),
        ),
    }


def _inputs():
    for factors in (
        [],
        [((), "P")],
        [((), "U")],
        [((), "F")],
        [((), "P"), ((), "P")],
        [((), "U"), ((), "P"), ((), "F")],
    ):
        yield 0, factors, [], 0

    big = 10 ** 95 + 815
    for origin in range(2):
        for table in ("PP", "PU", "PF", "UP", "FP", "UF", "FU"):
            yield 1, [((0,), table)], [-big], origin
    for origin in (0, 1, 6, 7, 8, 15):
        yield 4, [((2,), "PU")], [0, 0, 0, 0], origin
    for origin in (0, 2, 3, 4, 5, 6, 15):
        yield 4, [((3, 0), "PUFP"), ((1,), "FP")], [big, -big, big + 1, -big - 1], origin
    for origin in (0, 1, 252, 255):
        yield 8, [((6, 0, 4), "UPFFUPFU"), ((6, 0, 4), "UPFFUPFU")], [3] * 8, origin
    for origin in (0, 1, 31, 511, 1022, 1023):
        yield 10, [], [0] * 10, origin
        yield 10, [], [(-1) ** bit * big for bit in range(10)], origin
        yield 10, [((i,), "UP" if i % 3 else "PU") for i in range(10)], [0] * 10, origin

    rng = Random(248391316)
    for trial in range(330):
        n = 2 + trial % 9
        limit = 2 ** n
        anchor = rng.randrange(limit)
        factors = []
        kind = trial % 11
        if kind != 0:
            for _ in range(rng.randint(1, 12)):
                minimum_width = int(kind not in (1, 2))
                width = rng.randint(minimum_width, min(n, 5))
                scope = tuple(rng.sample(range(n), width))
                alphabet = ("PUF", "PPUF", "PPPPPUF")[kind % 3]
                table = [rng.choice(alphabet) for _ in range(2 ** width)]
                if kind >= 3:
                    position = sum(((anchor >> bit) & 1) * (2 ** place)
                                   for place, bit in enumerate(scope))
                    table[position] = "P"
                factors.append((scope, "".join(table)))
            if kind in (3, 6, 9):
                repeated = rng.choice(factors)
                factors.insert(rng.randrange(len(factors) + 1), repeated)
            if kind == 10:
                full_scope = tuple(rng.sample(range(n), n))
                table = "".join("P" if rng.randrange(4) else rng.choice("UF")
                                for _ in range(limit))
                factors.append((full_scope, table))
            if kind in (4, 9):
                factors.insert(rng.randrange(len(factors) + 1), ((), "P"))

        weight_sets = (
            [0],
            [-1, 0, 1],
            [3],
            [-8, -2, -2, -1],
            [0, 1, 7, 31],
            [-big, -big + 1, -3, 0, 3, big - 1, big],
            [-big * (2 ** bit) for bit in range(n)] + [big * (2 ** bit) for bit in range(n)],
        )
        weights = [rng.choice(weight_sets[trial % len(weight_sets)]) for _ in range(n)]
        origin = rng.choice((0, limit - 1, anchor, rng.randrange(limit)))
        yield n, factors, weights, origin


def cases():
    """Yield each input quadruple paired with all eight reference results."""
    for args in _inputs():
        yield args, _expected(*args)
