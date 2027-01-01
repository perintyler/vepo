#!/usr/bin/env python3
"""Independent exact checks of the joint contribution graph queries."""
from itertools import product
from math import prod
from pathlib import Path
from random import Random
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from decisions import Decisions, evaluate
from frontier import layers


def enumerate_case(n, factors, weights, origin):
    counts = {verdict: 0 for verdict in "PUF"}
    selected = [0] * n
    passing = {}
    for bits in product((0, 1), repeat=n):
        mask = sum(bit * (2**index) for index, bit in enumerate(bits))
        verdicts = [
            table[int("".join(str(bits[index]) for index in reversed(scope)) or "0", 2)]
            for scope, table in factors
        ]
        verdict = "F" if "F" in verdicts else "U" if "U" in verdicts else "P"
        counts[verdict] += 1
        if verdict == "P":
            passing[mask] = sum(weight for bit, weight in zip(bits, weights) if bit)
            for index, bit in enumerate(bits):
                selected[index] += bit
    best = min(passing, key=lambda mask: (-passing[mask], mask), default=None)
    repair = min(
        passing,
        key=lambda mask: ((origin ^ mask).bit_count(), -passing[mask], mask),
        default=None,
    )
    return tuple(counts[verdict] for verdict in "PUF"), best, repair, tuple(selected)


def check(compiled, weights, origin, expected):
    result = evaluate(compiled, weights, origin)
    assert isinstance(result, Decisions), result
    assert (result.counts, result.best, result.repair, result.selected) == expected, (
        len(weights),
        weights,
        origin,
        result,
        expected,
    )


def exhaustive_small():
    checked = 0
    for cells in product("PUF", repeat=4):
        for constant, scope in product("PUF", ((0, 1), (1, 0))):
            factors = [(scope, "".join(cells)), ((), constant)]
            compiled = layers(2, factors)
            for weights, origin in product(product((-1, 0, 1), repeat=2), range(4)):
                check(compiled, weights, origin, enumerate_case(2, factors, weights, origin))
                checked += 1
    return checked


def randomized_small(rng):
    checked = 0
    for _ in range(850):
        n = rng.randrange(11)
        factors = []
        for _ in range(rng.randrange(15)):
            width = rng.randrange(min(n, 6) + 1)
            scope = tuple(rng.sample(range(n), k=width))
            alphabet = rng.choice(("PPPUF", "PF", "PU", "P", "PUF"))
            factors.append((scope, "".join(rng.choices(alphabet, k=1 << width))))
        if factors and rng.randrange(3) == 0:
            factors += rng.choices(factors, k=3)
        compiled = layers(n, factors)
        for _ in range(3):
            weights = rng.choices((0, 1, -1, 10**90, -(10**90)), k=n)
            origin = rng.randrange(2**n)
            check(compiled, weights, origin, enumerate_case(n, factors, weights, origin))
            checked += 1
    return checked


def partitioned_wide(rng):
    n = 128
    block_sizes = [6] * 21 + [2]
    for variant in range(9):
        offset = 0
        factors = []
        blocks = []
        weights = rng.choices((0, 1, -1, 10**400, -(10**400)), k=n)
        origin = rng.randrange(2**n)
        for size in block_sizes:
            block_factors = []
            witness = rng.randrange(2**size)
            for _ in range(23):
                width = rng.randint(1, size)
                scope = tuple(rng.sample(range(size), k=width))
                table = list(rng.choices("PPPPPPPUUF", k=2**width))
                witness_cell = sum(((witness >> bit) & 1) << index for index, bit in enumerate(scope))
                table[witness_cell] = "P"
                block_factors.append((scope, "".join(table)))
            if variant == 8 and offset == 0:
                block_factors.append(((), "U"))
            counts, best, repair, selected = enumerate_case(
                size,
                block_factors,
                weights[offset:offset + size],
                (origin >> offset) % (2**size),
            )
            blocks.append((offset, counts, best, repair, selected))
            factors.extend((tuple(offset + bit for bit in scope), table)
                           for scope, table in block_factors)
            offset += size
        factors += [((0,), "PP")] * (512 - len(factors))
        rng.shuffle(factors)
        passing = prod(counts[0] for _, counts, _, _, _ in blocks)
        through_unknown = prod(sum(counts[:2]) for _, counts, _, _, _ in blocks)
        if passing:
            best = sum(best << offset for offset, _, best, _, _ in blocks)
            repair = sum(repair << offset for offset, _, _, repair, _ in blocks)
            selected = tuple(
                local * (passing // counts[0])
                for _, counts, _, _, selection in blocks
                for local in selection
            )
        else:
            best, repair, selected = None, None, (0,) * n
        expected = (passing, through_unknown - passing, 2**n - through_unknown), best, repair, selected
        compiled = layers(n, factors)
        check(compiled, weights, origin, expected)
        assert max(len(layer) for layer in compiled[1]) == 64
    return variant + 1


def linked_wide():
    n = 128
    full = 2**n - 1
    weights = [1, -1] * (n // 2)
    for different in ("U", "F"):
        factors = [((bit + 1, bit), f"P{different}{different}P") for bit in range(n - 1)]
        compiled = layers(n, factors)
        totals = (2, 2**n - 2, 0) if different == "U" else (2, 0, 2**n - 2)
        for origin in (0, 2**63, full, full ^ 2**64, (2**64 - 1) << 64):
            repair = full if origin.bit_count() > n // 2 else 0
            check(compiled, weights, origin, (totals, 0, repair, (1,) * n))
    compiled = layers(n, [])
    half = 2**(n - 1)
    weights = [0] * n
    check(compiled, weights, full, ((2**n, 0, 0), 0, full, (half,) * n))
    return 11



def overlapping_wide(rng):
    n = 128
    for _ in range(12):
        factors = []
        failing_edges = 0
        path_masks = [0] * 5
        disagreement_mask = 0
        for bit in range(n):
            path_masks[bit % 5] |= 1 << bit
            if bit < 5:
                continue
            desired_difference = rng.randrange(2)
            rejected = rng.choice(("U", "F"))
            failing_edges += rejected == "F"
            table = f"{rejected}PP{rejected}" if desired_difference else f"P{rejected}{rejected}P"
            factors.append(((bit, bit - 5), table))
            prior_bit = (disagreement_mask >> (bit - 5)) & 1
            disagreement_mask |= (prior_bit ^ desired_difference) << bit
        rng.shuffle(factors)
        compiled = layers(n, factors)
        edge_counts = tuple(len(layer) for layer in compiled[1])
        assert edge_counts == (2, 4, 8, 16, 32) + (64,) * (n - 9) + (32, 16, 8, 4)

        # Initial values for the five chains independently determine a pass.
        passing_masks = [
            disagreement_mask ^ sum(mask for mask, toggle in zip(path_masks, toggles) if toggle)
            for toggles in product((False, True), repeat=5)
        ]
        # The failing equality edges form a forest, reducing its components
        # by one for each constrained relation, regardless of its polarity.
        through_unknown = 2**(n - failing_edges)
        counts = (32, through_unknown - 32, 2**n - through_unknown)
        origin = rng.randrange(2**n)
        weights = rng.choices((0, 1, -1, 10**400, -(10**400)), k=n)
        utilities = {
            mask: sum(weight for bit, weight in enumerate(weights) if mask & (1 << bit))
            for mask in passing_masks
        }
        best = min(passing_masks, key=lambda mask: (-utilities[mask], mask))
        repair = min(passing_masks, key=lambda mask: ((origin ^ mask).bit_count(), -utilities[mask], mask))
        check(compiled, weights, origin, (counts, best, repair, (16,) * n))
    return 12


def main():
    rng = Random(19307)
    counts = {
        "exhaustive two-bit checks": exhaustive_small(),
        "random small checks": randomized_small(rng),
        "partitioned wide checks": partitioned_wide(rng),
        "linked/free wide checks": linked_wide(),
        "overlapping width-five wide checks": overlapping_wide(rng),
    }
    for label, count in counts.items():
        print(f"{label}: {count}")


if __name__ == "__main__":
    main()
