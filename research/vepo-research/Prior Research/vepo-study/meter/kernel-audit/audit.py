#!/usr/bin/env python3
"""Audit the shared frontier graph with independent truth-table evaluation."""

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from random import Random
import sys


VERDICTS = "PUF"


def load_layers():
    source = Path(__file__).resolve().parents[1] / "shared" / "frontier.py"
    spec = spec_from_file_location("audited_frontier", source)
    module = module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(module)
    return module.layers


def verdict(mask, factors):
    values = []
    for scope, table in factors:
        digits = ["1" if mask & (1 << bit) else "0" for bit in reversed(scope)]
        values.append(table[int("".join(digits) or "0", 2)])
    return max(values, key=VERDICTS.index, default="P")


def frontier_bits(cut, factors):
    return {
        bit
        for scope, _ in factors
        if any(other >= cut for other in scope)
        for bit in scope
        if bit < cut
    }


def projection(mask, bits):
    return tuple(bool(mask & (1 << bit)) for bit in sorted(bits))


def inspect_graph(layers, n, factors):
    saved = factors.copy()
    initial, graph = layers(n, factors)
    assert factors == saved
    assert initial == verdict(0, [factor for factor in factors if not factor[0]])
    assert isinstance(graph, tuple) and len(graph) == n

    frontier = [frontier_bits(cut, factors) for cut in range(n + 1)]
    widths = [len(bits) for bits in frontier]
    prefixes = {0: 0}
    transitions = []

    for bit, layer in enumerate(graph):
        assert isinstance(layer, tuple)
        assert len(layer) == 2 ** (widths[bit] + 1)
        closed = [factor for factor in factors if factor[0] and max(factor[0]) == bit]
        transition = {}
        next_prefixes = {}

        for edge in layer:
            assert isinstance(edge, tuple) and len(edge) == 4
            src, dst, chosen, label = edge
            assert type(src) is int and type(dst) is int
            assert type(chosen) is int and chosen in (0, 1)
            assert src in prefixes and (src, chosen) not in transition

            prefix = prefixes[src] | (chosen << bit)
            assert label == verdict(prefix, closed)
            previous = next_prefixes.setdefault(dst, prefix)
            assert projection(previous, frontier[bit + 1]) == projection(
                prefix, frontier[bit + 1]
            )
            transition[src, chosen] = dst, label

        assert set(transition) == {(src, chosen) for src in prefixes for chosen in (0, 1)}
        assert len(next_prefixes) == 2 ** widths[bit + 1]
        assert len(
            {projection(prefix, frontier[bit + 1]) for prefix in next_prefixes.values()}
        ) == len(next_prefixes)
        transitions.append(transition)
        prefixes = next_prefixes

    assert set(prefixes) == {0}
    return initial, transitions, widths


def exhaustive(layers, n, factors):
    initial, transitions, _ = inspect_graph(layers, n, factors)
    paths = set()
    for mask in range(1 << n):
        src, labels, path = 0, [initial], []
        for bit, transition in enumerate(transitions):
            chosen = (mask >> bit) & 1
            dst, label = transition[src, chosen]
            path.append((src, dst, chosen))
            labels.append(label)
            src = dst
        assert src == 0
        assert max(labels, key=VERDICTS.index) == verdict(mask, factors)
        assert tuple(path) not in paths
        paths.add(tuple(path))
    return len(paths)


def random_factor(rng, n):
    scope = tuple(rng.sample(range(n), rng.randrange(n + 1)))
    table = "".join(rng.choices(VERDICTS, k=1 << len(scope)))
    return scope, table


def make_sparse_case(rng):
    n = 128
    factors = [((), label) for label in "PUPU"]
    for bit in range(1, n):
        scope = list(range(max(0, bit - 5), bit + 1))
        rng.shuffle(scope)
        factors.append((tuple(scope), "".join(rng.choices(VERDICTS, k=1 << len(scope)))))
    while len(factors) < 512:
        if len(factors) % 5 == 0:
            factors.append(rng.choice(factors))
            continue
        bit = rng.randrange(n)
        candidates = range(max(0, bit - 5), bit + 1)
        scope = tuple(rng.sample(candidates, rng.randrange(1, len(candidates) + 1)))
        factors.append((scope, "".join(rng.choices(VERDICTS, k=1 << len(scope)))))
    rng.shuffle(factors)
    return n, factors


def main():
    layers = load_layers()
    rng = Random(314159)
    directed = [
        (0, []),
        (0, [((), "P"), ((), "U"), ((), "P")]),
        (0, [((), "F"), ((), "P"), ((), "U"), ((), "F")]),
        (5, []),
        (5, [((), "U"), ((), "F"), ((), "P")]),
        (7, [
            ((6, 0, 4), "PUFUFPPU"),
            ((1, 5, 3), "UFPUPUFP"),
            ((6, 0, 4), "PUFUFPPU"),
            ((6, 0, 4), "FPPUUPUP"),
            ((4, 6, 0), "PUFPFUUP"),
            ((2,), "PU"),
        ]),
    ]
    assignments = sum(exhaustive(layers, n, factors) for n, factors in directed)
    for _ in range(400):
        n = rng.randrange(9)
        factors = [random_factor(rng, n) for _ in range(rng.randrange(15))]
        if factors:
            factors.extend(rng.choices(factors, k=rng.randrange(4)))
            rng.shuffle(factors)
        assignments += exhaustive(layers, n, factors)

    n, factors = make_sparse_case(rng)
    _, transitions, widths = inspect_graph(layers, n, factors)
    edges = sum(map(len, transitions))
    bound = n * 2 ** (max(widths) + 1)
    assert (n, len(factors), max(widths)) == (128, 512, 5)
    assert edges == sum(2 ** (min(bit, 5) + 1) for bit in range(n))
    assert edges <= bound
    print(f"Exhaustive truth-table checks passed for {len(directed) + 400} cases and {assignments:,} assignments.")
    print(f"Sparse check passed for {n} bits, {len(factors)} factors, frontier {max(widths)}, and {edges:,} edges (bound {bound:,}).")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run without Python optimization so assertions remain enabled.")
    main()
