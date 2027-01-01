"""Independent meter test oracle. Run with --self-test or candidate module paths."""

import contextlib
import importlib.util
import io
import itertools
import json
import math
import random
import sys
from dataclasses import dataclass
from pathlib import Path


SEVERITY = {"P": 0, "U": 1, "F": 2}
LETTERS = "ABCD"


def verdict(mask, factors):
    severity = 0
    for scope, table in factors:
        position = sum(((mask >> bit) & 1) << j for j, bit in enumerate(scope))
        severity = max(severity, SEVERITY[table[position]])
        if severity == 2:
            break
    return severity


def utility(mask, weights):
    result = 0
    while mask:
        bit = mask & -mask
        result += weights[bit.bit_length() - 1]
        mask ^= bit
    return result


def best_key(mask, weights):
    return -utility(mask, weights), mask


def closest_key(mask, weights, origin):
    return (mask ^ origin).bit_count(), *best_key(mask, weights)


def brute(n, factors, weights, origin):
    counts = [0, 0, 0]
    passing = []
    for mask in range(1 << n):
        severity = verdict(mask, factors)
        counts[severity] += 1
        if severity == 0:
            passing.append(mask)
    best = min(passing, key=lambda mask: best_key(mask, weights), default=None)
    closest = min(
        passing, key=lambda mask: closest_key(mask, weights, origin), default=None
    )
    selected = tuple(sum(mask >> bit & 1 for mask in passing) for bit in range(n))
    return tuple(counts), best, closest, selected


def masks_on(bits):
    return [
        sum(((pattern >> j) & 1) << bit for j, bit in enumerate(bits))
        for pattern in range(1 << len(bits))
    ]


def weight_list(n, rng, mode):
    large = 1 << 209
    palette = [-large - 7, -large, -5, -1, 0, 0, 1, 5, large, large + 7]
    if mode == 0:
        return [0] * n
    if mode == 1:
        return [(-1) ** i * large for i in range(n)]
    if mode == 2:
        return [large] * n
    return [rng.choice(palette) for _ in range(n)]


def biased_factor(rng, bits, planted=None):
    scope = tuple(rng.sample(bits, len(bits)))
    table = rng.choices("PPPPPPUF", k=1 << len(scope))
    if planted is not None:
        position = sum(((planted >> bit) & 1) << j for j, bit in enumerate(scope))
        table[position] = "P"
    return scope, "".join(table)


def small_cases():
    rng = random.Random(0x3872D4A1)
    inputs = []
    for length in range(5):
        for tables in itertools.product("PUF", repeat=length):
            inputs.append((0, [((), table) for table in tables], [], 0))
    for length in [1, 2]:
        unary = ["".join(table) for table in itertools.product("PUF", repeat=2)]
        for tables in itertools.product(unary, repeat=length):
            for origin in [0, 1]:
                inputs.append((1, [((0,), table) for table in tables], [0], origin))
    for i, table in enumerate(itertools.product("PUF", repeat=4)):
        for scope in [(0, 1), (1, 0)]:
            for origin in range(4):
                factors = [(scope, "".join(table))]
                if origin % 2:
                    factors.append((scope[::-1], "".join(table[::-1])))
                inputs.append((2, factors, weight_list(2, rng, i % 5), origin))
    huge = 1 << 202
    inputs.extend([
        (2, [((1, 0), "UPPF")], [huge, huge], 0),
        (2, [((1, 0), "UPPF")], [huge, huge + 1], 0),
        (2, [((1, 0), "UPPF")], [-huge, huge], 1),
        (4, [((3, 0, 2, 1), "FPPFPPFPFUPUUFPU")], [0, 0, 0, 0], 15),
        (11, [], weight_list(11, rng, 3), 1395),
        (11, [((), "U")], weight_list(11, rng, 3), 1395),
        (11, [((), "F"), ((), "U")], weight_list(11, rng, 3), 1395),
    ])
    for i in range(240):
        n = rng.randrange(1, 12)
        planted = rng.randrange(1 << n) if i % 3 else None
        factors = []
        for _ in range(rng.randrange(1, 14)):
            if factors and rng.randrange(8) == 0:
                factors.append(rng.choice(factors))
                continue
            arity = rng.randrange(0, min(8, n) + 1)
            if arity == 0 and i % 4:
                arity = 1
            bits = rng.sample(range(n), arity)
            factors.append(biased_factor(rng, bits, planted))
        weights = weight_list(n, rng, i % 7)
        origin = rng.randrange(1 << n)
        inputs.append((n, factors, weights, origin))
    return [(case, brute(*case)) for case in inputs]


@dataclass
class Population:
    passing: int
    nonfailing: int
    best: int | None
    closest: int | None
    selected: dict[int, int]


def population(bits, candidates, factors, weights, origin, fixed=0):
    """Summarize one independent component, possibly conditioned on fixed bits."""
    passing = []
    nonfailing = 0
    for mask in candidates:
        severity = verdict(mask | fixed, factors)
        if severity < 2:
            nonfailing += 1
        if severity == 0:
            passing.append(mask)
    return Population(
        len(passing),
        nonfailing,
        min(passing, key=lambda mask: best_key(mask, weights), default=None),
        min(passing, key=lambda mask: closest_key(mask, weights, origin), default=None),
        {bit: sum(mask >> bit & 1 for mask in passing) for bit in bits},
    )


def independent(parts, n):
    """Cartesian product of populations on pairwise disjoint sets of bits."""
    passing = math.prod(part.passing for part in parts)
    nonfailing = math.prod(part.nonfailing for part in parts)
    selected = [0] * n
    best = closest = None
    if passing:
        best = sum(part.best for part in parts)
        closest = sum(part.closest for part in parts)
        for part in parts:
            multiplier = passing // part.passing
            for bit, count in part.selected.items():
                selected[bit] = count * multiplier
    return passing, nonfailing, best, closest, tuple(selected)


def disjoint(options, n, weights, origin):
    """Union of populations distinguished by assignments to fixed seed bits."""
    passing = sum(option[0] for option in options)
    nonfailing = sum(option[1] for option in options)
    best = min(
        (option[2] for option in options if option[2] is not None),
        key=lambda mask: best_key(mask, weights),
        default=None,
    )
    closest = min(
        (option[3] for option in options if option[3] is not None),
        key=lambda mask: closest_key(mask, weights, origin),
        default=None,
    )
    selected = tuple(sum(option[4][bit] for option in options) for bit in range(n))
    return (passing, nonfailing - passing, (1 << n) - nonfailing), best, closest, selected


def finish(rng, n, factors, weights, origin, options, duplicate_to=None):
    if duplicate_to is not None:
        original = factors or [((), "P")]
        factors = factors + rng.choices(original, k=duplicate_to - len(factors))
    rng.shuffle(factors)
    return (n, factors, weights, origin), disjoint(options, n, weights, origin)


def products(rng, n, mode):
    weights = weight_list(n, rng, mode % 7)
    origin = rng.randrange(1 << n)
    plant = rng.randrange(1 << n)
    factors = []
    parts = []
    for first in range(0, n, 6):
        chunk = list(range(first, min(first + 6, n)))
        rng.shuffle(chunk)
        widths = [len(chunk)] if mode % 3 == 0 else [2, 3, 1]
        for size in widths:
            bits, chunk = chunk[:size], chunk[size:]
            if not bits:
                continue
            local = []
            if mode % 8 not in [0, 1, 2, 3]:
                local = [
                    biased_factor(rng, bits, plant),
                    biased_factor(rng, rng.sample(bits, rng.randrange(1, len(bits) + 1)), plant),
                ]
            if first == 0 and not factors and mode % 8 in [1, 2, 3]:
                local.append(((), "PUF"[mode % 8 - 1]))
            factors.extend(local)
            parts.append(population(bits, masks_on(bits), local, weights, origin))
    duplicate_to = 512 if mode % 7 == 0 else None
    return finish(rng, n, factors, weights, origin, [independent(parts, n)], duplicate_to)


def hub(rng, n, mode):
    weights = weight_list(n, rng, mode % 7)
    origin = rng.randrange(1 << n)
    plant = rng.randrange(1 << n)
    shared = list(range(min(5, n - 1)))
    shared_factors = [biased_factor(rng, shared, plant)]
    leaves = {}
    for bit in range(len(shared), n):
        used = shared if bit % 5 == 0 else rng.sample(shared, min(len(shared), bit % 5))
        protected = plant if mode % 5 != 0 else None
        if mode % 4 == 0 and bit % 3:
            scope = tuple(rng.sample(used + [bit], len(used) + 1))
            table = ["P"] * (1 << len(scope))
            table[rng.randrange(len(table))] = rng.choice("UF")
            leaves[bit] = [(scope, "".join(table))]
        else:
            leaves[bit] = [biased_factor(rng, used + [bit], protected)]
        if bit % 11 == 0:
            leaves[bit].append(biased_factor(rng, [bit], protected))
    factors = shared_factors + [
        factor for leaf_factors in leaves.values() for factor in leaf_factors
    ]
    options = []
    for fixed in masks_on(shared):
        parts = [population(shared, [fixed], shared_factors, weights, origin)]
        parts.extend(
            population([bit], [0, 1 << bit], leaves[bit], weights, origin, fixed)
            for bit in leaves
        )
        options.append(independent(parts, n))
    duplicate_to = 512 if mode % 4 == 3 else None
    return finish(rng, n, factors, weights, origin, options, duplicate_to)


def transition(rng, output, inputs, truth):
    scope = tuple(rng.sample(inputs + [output], len(inputs) + 1))
    table = []
    for mask in range(1 << len(scope)):
        values = {bit: mask >> j & 1 for j, bit in enumerate(scope)}
        index = sum(values[bit] << j for j, bit in enumerate(inputs))
        table.append("P" if values[output] == truth[index] else "F")
    return scope, "".join(table)


def recurrence(rng, n, mode):
    weights = weight_list(n, rng, mode % 7)
    origin = rng.randrange(1 << n)
    width = 5 - mode % 3 if mode % 2 else 5
    block_size = n if mode % 3 else 13
    factors = []
    parts = []
    for first in range(0, n, block_size):
        bits = list(range(first, min(first + block_size, n)))
        seeds = masks_on(bits[:width])
        transitions = []
        for i, bit in enumerate(bits[width:], width):
            inputs = bits[i - width:i]
            truth = [rng.randrange(2) for _ in range(1 << width)]
            transitions.append(transition(rng, bit, inputs, truth))
            seeds = [
                mask | (truth[(mask >> inputs[0]) & ((1 << width) - 1)] << bit)
                for mask in seeds
            ]
        plant = rng.choice(seeds)
        extras = []
        if mode % 4:
            for i in range(0, len(bits), 11):
                window = bits[i:i + width + 1]
                protected = plant if mode % 4 in [1, 2] else None
                extras.append(biased_factor(rng, window, protected))
        factors.extend(transitions + extras)
        # Each seed determines all output bits. All other masks already fail.
        parts.append(population(bits, seeds, extras, weights, origin))
    duplicate_to = 512 if mode % 5 == 0 else None
    return finish(rng, n, factors, weights, origin, [independent(parts, n)], duplicate_to)


def frontier(n, factors):
    return max(
        len({
            bit
            for scope, _ in factors
            if any(bit >= prefix for bit in scope)
            for bit in scope
            if bit < prefix
        })
        for prefix in range(n + 1)
    )


def wide_cases():
    rng = random.Random(0xD7CC89BF)
    cases = []
    for generate in [products, hub, recurrence]:
        for mode in range(24):
            n = [128, 128, 127, 101, 65, 96][mode % 6]
            case, expected = generate(rng, n, mode)
            nn, factors, weights, origin = case
            assert nn == len(weights) and 0 <= origin < 1 << nn
            assert len(factors) <= 512 and frontier(nn, factors) <= 5
            assert all(
                len(set(scope)) == len(scope)
                and all(0 <= bit < nn for bit in scope)
                and len(table) == 1 << len(scope)
                and set(table) <= set(SEVERITY)
                for scope, table in factors
            )
            cases.append((case, expected))
    return cases


def self_test():
    rng = random.Random(0x786329B)
    checked = 0
    for generate in [products, hub, recurrence]:
        for mode in range(32):
            for n in [2, 5, 7, 11]:
                case, expected = generate(rng, n, mode)
                assert brute(*case) == expected, (generate.__name__, mode, n)
                checked += 1
    small = small_cases()
    wide = wide_cases()
    assert brute(2, [((1, 0), "PUFF")], [2, 5], 3) == ((1, 1, 2), 0, 0, (0, 0))
    assert brute(2, [((1, 0), "UPPF")], [7, 7], 0) == ((2, 1, 1), 1, 1, (1, 1))
    assert brute(2, [((1, 0), "UPPF")], [7, 8], 1) == ((2, 1, 1), 2, 1, (1, 1))
    assert max(frontier(case[0], case[1]) for case, _ in wide) == 5
    assert max(len(case[1]) for case, _ in wide) == 512
    assert max(case[0] for case, _ in wide) == 128
    print(json.dumps({"small_cases": len(small), "wide_cases": len(wide), "cross_checks": checked}))


def check(solve, letter, cases):
    for index, ((n, factors, weights, origin), expected) in enumerate(cases):
        want = expected[LETTERS.index(letter)]
        passed_factors = factors.copy()
        passed_weights = weights.copy()
        output = io.StringIO()
        try:
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                got = solve(n, passed_factors, passed_weights, origin)
            if passed_factors != factors or passed_weights != weights:
                return False, {"case": index, "error": "mutated inputs"}
            if output.getvalue():
                return False, {"case": index, "error": "wrote output"}
            if type(got) is not type(want) or got != want:
                return False, {"case": index, "error": "incorrect return value"}
            if isinstance(got, tuple) and any(type(item) is not int for item in got):
                return False, {"case": index, "error": "tuple entries must be integers"}
        except (Exception, SystemExit) as error:
            return False, {"case": index, "error": f"{type(error).__name__}: {error}"}
    return True, None


def validate(path, small, wide):
    report = {
        "path": str(path), "small": False, "wide": False,
        "small_cases": len(small), "wide_cases": len(wide),
    }
    letter = path.stem
    try:
        if path.name not in {f"{letter}.py" for letter in LETTERS}:
            raise ValueError("expected basename A.py, B.py, C.py or D.py")
        report["bytes"] = path.stat().st_size
        spec = importlib.util.spec_from_file_location(f"_meter_{letter}", path)
        module = importlib.util.module_from_spec(spec)
        output = io.StringIO()
        sys.modules[spec.name] = module
        try:
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                spec.loader.exec_module(module)
        finally:
            del sys.modules[spec.name]
        if output.getvalue():
            raise ValueError("wrote output while importing")
        solve = module.solve
    except (Exception, SystemExit) as error:
        report["load_error"] = f"{type(error).__name__}: {error}"
        return report
    for label, cases in [("small", small), ("wide", wide)]:
        report[label], detail = check(solve, letter, cases)
        if detail is not None:
            report[f"{label}_failure"] = detail
    return report


def main():
    sys.dont_write_bytecode = True
    if sys.argv[1:] == ["--self-test"]:
        self_test()
        return
    if len(sys.argv) < 2:
        raise SystemExit("usage: validate.py /path/to/A.py [/path/to/B.py ...]")
    small = small_cases()
    wide = wide_cases()
    for path in map(Path, sys.argv[1:]):
        print(json.dumps(validate(path, small, wide)), flush=True)


if __name__ == "__main__":
    main()
