"""Deterministic validation of the four standalone width tasks."""

from contextlib import redirect_stdout
import copy
import io
import itertools
import json
from pathlib import Path
import random
import sys
import types


def frontier_reference(rows):
    complete = [index for index, row in enumerate(rows) if None not in row]
    dominated = set()
    for left, right in itertools.permutations(complete, 2):
        a, b = rows[left], rows[right]
        if a != b and all(x <= y for x, y in zip(a, b)):
            dominated.add(right)
    return [index for index in range(len(rows)) if index not in dominated]


def blockers_reference(edges):
    membership = {}
    for occurrence, edge in enumerate(edges):
        for author in edge:
            membership.setdefault(author, set()).add(occurrence)
    result = []
    for left, right in itertools.combinations(sorted(membership), 2):
        count = len(membership[left] & membership[right])
        if count:
            result.append((left, right, count))
    return result


def separator_reference(order, scopes):
    scope_sets = [set(scope) for scope in scopes]
    result = []
    for size in range(len(order) + 1):
        prefix = set(order[:size])
        boundary = set()
        for scope in scope_sets:
            if scope - prefix:
                boundary.update(scope & prefix)
        result.append(tuple(sorted(boundary)))
    return result


def exhaustive_budget(costs, limit):
    available = [index for index, cost in enumerate(costs) if cost is not None]
    for count in range(len(available), -1, -1):
        for choice in itertools.combinations(available, count):
            if sum(costs[index] for index in choice) <= limit:
                return choice


def large_budget_reference(costs, limit):
    # Row i gives the minimum cost for each feasible cardinality in suffix i.
    suffix = [[] for _ in range(len(costs) + 1)]
    suffix[-1] = [0]
    for index in range(len(costs) - 1, -1, -1):
        previous = suffix[index + 1]
        cost = costs[index]
        current = previous.copy()
        if cost is not None:
            for count, subtotal in enumerate(previous, 1):
                candidate = subtotal + cost
                if candidate > limit:
                    continue
                if count == len(current):
                    current.append(candidate)
                else:
                    current[count] = min(current[count], candidate)
        suffix[index] = current
    remaining = len(suffix[0]) - 1
    result = []
    for index, cost in enumerate(costs):
        if not remaining:
            break
        later = suffix[index + 1]
        if cost is not None and remaining <= len(later) and cost + later[remaining - 1] <= limit:
            result.append(index)
            limit -= cost
            remaining -= 1
    return tuple(result)


def frontier_cases():
    values = (0, 1, None)
    choices = tuple(itertools.product(values, repeat=2))
    for size in range(4):
        for rows in itertools.product(choices, repeat=size):
            yield list(rows),
    rng = random.Random(1723)
    for _ in range(180):
        width = rng.randint(1, 10)
        count = rng.randint(0, 30)
        yield [tuple(rng.choice((0, 1, 2, 3, None)) for _ in range(width))
               for _ in range(count)],
    big = 10 ** 90
    yield [(big, 0), (1, big), (big, 0), (None, 0), (0, None),
           (None, None), (big + 1, 0), (1, big + 1)],
    yield [(x, 200 - x, 0) for x in range(201)] * 2 + [(0, 0, 1), (5, 5, None)],
    yield [(x, x, x) for x in range(350, -1, -1)] + [(0, 0, 0)],


def blockers_cases():
    for n in range(4):
        edges = tuple(edge for size in range(4)
                      for edge in itertools.product(range(n), repeat=size))
        for count in range(3):
            for batch in itertools.product(edges, repeat=count):
                yield n, list(batch)
    rng = random.Random(4199)
    for _ in range(180):
        n = rng.randrange(25)
        choices = [tuple(rng.choices(range(n), k=rng.randrange(15)))
                   for _ in range(8)] if n else [()]
        yield n, rng.choices(choices, k=rng.randrange(40))
    yield 100_000, [(), (99_999,), (99_999, 12, 99_999, 1),
                    (12, 1), (12, 99_999, 99_999, 1)]
    yield 25_000, [(index, index + 1, index) for index in range(1500)]
    yield 120, [tuple(range(70)), tuple(range(35, 120)), (119, 119, 0)]


def separator_cases():
    for n in range(4):
        choices = tuple(scope for size in range(3)
                        for scope in itertools.product(range(n), repeat=size))
        for order in itertools.permutations(range(n)):
            for count in range(3):
                for scopes in itertools.product(choices, repeat=count):
                    yield list(order), list(scopes)
    rng = random.Random(6719)
    for _ in range(180):
        n = rng.randrange(1, 30)
        order = rng.sample(range(n), n)
        choices = [tuple(rng.choices(range(n), k=rng.randrange(16))) for _ in range(10)]
        yield order, rng.choices(choices, k=rng.randrange(32))
    n = 750
    yield list(reversed(range(n))), [(index, index + 1, index) for index in range(n - 1)]
    yield rng.sample(range(n), n), [tuple(range(0, n, 2)), tuple(range(1, n, 2)),
                                   (0, n - 1), (), (n // 2,) * 20]


def budget_cases():
    for size in range(6):
        for costs in itertools.product((0, 1, 3, None), repeat=size):
            for limit in (0, 1, 2, 3, 4, 6, 9):
                yield (list(costs), limit), exhaustive_budget
    rng = random.Random(8317)
    for _ in range(180):
        costs = [rng.choice((0, 1, 2, 3, 7, 50, None))
                 for _ in range(rng.randint(6, 12))]
        yield (costs, rng.randrange(65)), exhaustive_budget
    big = 10 ** 80
    cases = [
        ([None] * 500, big),
        ([0] * 500, 0),
        ([big] * 500, big * 499),
        ([big + 1] + [big] * 249 + [1] * 250, big * 100 + 251),
        ([100, 2, 1, None, 3, 2, 0] * 71 + [None, 0, 7], 299),
        ([None, 0, big, big + 1] * 125, 113 * big + 74),
    ]
    for _ in range(16):
        costs = [rng.choice((None, 0, rng.randrange(10 ** 70))) for _ in range(500)]
        cases.append((costs, rng.randrange(120) * 10 ** 69))
    for args in cases:
        yield args, large_budget_reference


TASKS = {
    "A.py": ("frontier", frontier_cases, frontier_reference),
    "B.py": ("blockers", blockers_cases, lambda n, edges: blockers_reference(edges)),
    "C.py": ("separator", separator_cases, separator_reference),
    "D.py": ("budget", budget_cases, None),
}


def same_value(actual, expected):
    if type(actual) is not type(expected):
        return False
    if type(expected) in (list, tuple):
        return len(actual) == len(expected) and all(
            same_value(left, right) for left, right in zip(actual, expected))
    return actual == expected


def short(value):
    representation = repr(value)
    return representation if len(representation) <= 280 else representation[:277] + "..."


def validate(path):
    name, cases, reference = TASKS[path.name]
    source = path.read_bytes()
    if len(source) > 1800:
        raise ValueError(f"source has {len(source)} bytes, maximum is 1800")
    module = types.ModuleType("_width_candidate")
    module.__file__ = str(path)
    code = compile(source.decode("utf-8-sig"), str(path), "exec")
    sys.modules[module.__name__] = module
    try:
        exec(code, module.__dict__)
        function = getattr(module, name)
        for number, case in enumerate(cases(), 1):
            args, oracle = case if reference is None else (case, reference)
            expected = oracle(*args)
            original = copy.deepcopy(args)
            try:
                actual = function(*args)
            except BaseException as error:
                if isinstance(error, KeyboardInterrupt):
                    raise
                raise ValueError(f"case {number}, input {short(original)} raised "
                                 f"{type(error).__name__}: {error}") from error
            if not same_value(args, original):
                raise ValueError(f"case {number} mutated input {short(original)}")
            if not same_value(actual, expected):
                raise ValueError(f"case {number}, input {short(original)}: "
                                 f"expected {short(expected)}, got {short(actual)}")
    finally:
        sys.modules.pop(module.__name__, None)


def main(paths):
    sys.dont_write_bytecode = True
    base_search_path = sys.path.copy()
    candidate_directories = {Path(__file__).resolve().parent}
    candidate_directories.update(Path(path).resolve().parent for path in paths)
    sys.path[:] = [entry for entry in base_search_path
                   if Path(entry).resolve() not in candidate_directories]
    for supplied in paths:
        row = {"path": supplied, "passed": False}
        try:
            with redirect_stdout(io.StringIO()):
                validate(Path(supplied))
        except KeyboardInterrupt:
            raise
        except BaseException as error:
            row["reason"] = f"{type(error).__name__}: {error}"
        else:
            row["passed"] = True
        print(json.dumps(row), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
