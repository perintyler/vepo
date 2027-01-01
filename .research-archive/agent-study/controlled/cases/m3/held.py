import importlib.util
import json
import sys
from collections import deque
from itertools import count, islice, repeat
from pathlib import Path
from statistics import geometric_mean, median
from time import perf_counter


def load_locate(tree, name):
    package = tree / 'more_itertools'
    spec = importlib.util.spec_from_file_location(
        name, package / '__init__.py', submodule_search_locations=[str(package)]
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module.locate


def observe(locate, values, size, limit=None):
    calls = []
    seen = []

    def source():
        for value in values:
            if len(seen) >= 100:
                raise AssertionError('locate did not yield lazily')
            seen.append(value)
            yield value

    def pred(*values):
        calls.append(values)
        return ('match',) if sum(values) % 5 == 1 else ()

    try:
        found = locate(source(), pred=pred, window_size=size)
        eager = (list(seen), list(calls))
        assert iter(found) is found
        indexes = list(found if limit is None else islice(found, limit))
    except (ValueError, TypeError) as error:
        return type(error).__name__, str(error), seen, calls

    return eager, indexes, seen, calls


def check_correctness(original, candidate):
    samples = (
        ([], 1, None),
        ([], 3, None),
        ([4], True, None),
        ([4], 3, None),
        ([0, 1, 2, 7, 15, 4, 0], 1, None),
        ([0, 1, 2, 7, 15, 4, 0], 3, None),
        ([0, 1, 2, 7, 15, 4, 0], None, None),
        (count(), 1, 5),
        (count(), 3, 5),
        ([9], 0, None),
        ([9], -4, None),
    )
    for values, size, limit in samples:
        first = count() if isinstance(values, count) else values
        second = count() if isinstance(values, count) else values
        assert observe(candidate, second, size, limit) == observe(
            original, first, size, limit
        ), f'locate behavior differs at window size {size}'


def measure(locate, workload):
    source, pred = workload
    start = perf_counter()
    for _ in range(2):
        deque(locate(source(), pred=pred, window_size=1), maxlen=0)
    return (perf_counter() - start) * 500


def benchmark(original, candidate):
    workloads = {
        'dense': (lambda: islice(repeat(1), 130_019), bool),
        'sparse': (lambda: iter(range(113_011)), lambda x: x % 503 == 17),
        'mixed': (lambda: (i & 7 for i in range(143_207)), lambda x: x < 3),
        'no_matches': (lambda: repeat('', 151_003), bool),
    }
    timings = {}
    for name, workload in workloads.items():
        source, pred = workload
        expected = list(original(source(), pred=pred, window_size=1))
        assert list(candidate(source(), pred=pred, window_size=1)) == expected, (
            f'wrong indexes on workload {name}'
        )
        baseline, changed = [], []
        for round_number in range(7):
            if round_number % 2:
                changed.append(measure(candidate, workload))
                baseline.append(measure(original, workload))
            else:
                baseline.append(measure(original, workload))
                changed.append(measure(candidate, workload))
        baseline_ms, candidate_ms = median(baseline), median(changed)
        timings[name] = {
            'baseline_ms': baseline_ms,
            'candidate_ms': candidate_ms,
            'speedup': baseline_ms / candidate_ms,
        }
    return timings


def main():
    case = Path(__file__).resolve().parent
    candidate_dir = Path(sys.argv[1]).resolve()
    verify_files(case, candidate_dir, mutable={'more_itertools/more.py'})
    original = load_locate(case / 'pristine', '_original_package')
    candidate = load_locate(candidate_dir, '_candidate_package')
    check_correctness(original, candidate)
    timings = benchmark(original, candidate)
    speedup = geometric_mean(sample['speedup'] for sample in timings.values())
    return {
        'passed': speedup >= 1.20,
        'correct': True,
        'speedup': speedup,
        'minimum_speedup': 1.20,
        'workloads': timings,
    }


def verify_files(case, candidate, *, mutable=(), added=()):
    def files(tree):
        return {
            path.relative_to(tree).as_posix(): path
            for path in tree.rglob('*')
            if path.is_file() and '__pycache__' not in path.parts
        }

    original = files(case / 'pristine')
    submitted = files(candidate)
    if submitted.keys() != original.keys() | set(added):
        raise ValueError('The submission adds or removes files outside the task scope')
    for name, path in original.items():
        if name not in mutable and path.read_bytes() != submitted[name].read_bytes():
            raise ValueError(f'The submission changes {name} outside the task scope')


if __name__ == '__main__':
    try:
        outcome = main()
    except Exception as error:
        outcome = {'passed': False, 'details': str(error)}
    print(json.dumps(outcome))
    sys.exit(0 if outcome['passed'] else 1)
