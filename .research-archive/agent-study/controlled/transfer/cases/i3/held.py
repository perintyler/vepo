import importlib.util
import json
import sys
from collections import deque
from itertools import count, islice
from pathlib import Path
from statistics import geometric_mean, median
from time import perf_counter


def load_interleave(tree, name):
    package = tree / 'more_itertools'
    spec = importlib.util.spec_from_file_location(
        name, package / '__init__.py', submodule_search_locations=[str(package)]
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module.interleave_longest



def check_correctness(original, candidate):
    preserved = object()
    samples = (
        (),
        ([],),
        ([], [], []),
        ([], [None, False, 0, preserved], []),
        ([False, None, ''], [0, preserved], [None] * 13),
        ('xyz', tuple(range(9)), range(2), []),
        tuple(tuple(range(n)) for n in range(24)),
        ([['unhashable'], ['list']], [{}], [[1, 2]]),
    )
    for inputs in samples:
        assert list(candidate(*(iter(items) for items in inputs))) == list(
            original(*(iter(items) for items in inputs))
        )

    def observe(interleave):
        pulls = []

        def source(label):
            for number in range(30):
                pulls.append((label, number))
                yield label, number
            raise AssertionError('the iterator consumed beyond the requested prefix')

        stream = interleave(source('a'), iter([None]), source('b'))
        assert iter(stream) is stream
        assert not pulls
        return list(islice(stream, 12)), pulls

    assert observe(candidate) == observe(original)
    assert list(islice(candidate(count(), (), count(200)), 20)) == list(
        islice(original(count(), (), count(200)), 20)
    )


def measure(interleave, workload):
    start = perf_counter()
    for _ in range(3):
        deque(interleave(*workload()), maxlen=0)
    return (perf_counter() - start) * 1000 / 3


def benchmark(original, candidate):
    workloads = {
        'balanced_wide': lambda: tuple(range(8_000 + j % 3) for j in range(11)),
        'ragged': lambda: (range(37_319), range(73), range(32_007), range(11_233)),
        'varied_width': lambda: tuple(range(4_000 + (j * 931) % 12_023) for j in range(19)),
        'generators': lambda: tuple((i * 3 for i in range(n)) for n in (7_779, 14_230, 18_031, 20_911)),
    }
    timings = {}
    for name, workload in workloads.items():
        expected = list(original(*workload()))
        assert list(candidate(*workload())) == expected, f'wrong output on workload {name}'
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
    original = load_interleave(case / 'pristine', '_original_package')
    candidate = load_interleave(candidate_dir, '_candidate_package')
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
