import json
import subprocess
import sys
from pathlib import Path


CHECKS = """
import sys

sys.path.insert(0, sys.argv[1])
from more_itertools import all_unique


class Modulo:
    def __init__(self):
        self.calls = []

    def __bool__(self):
        return False

    def __call__(self, value):
        self.calls.append(value)
        return [value % 3]


class NoTruthTest:
    def __bool__(self):
        raise AssertionError('the key itself was truth-tested')

    def __call__(self, value):
        return value * value


key = Modulo()
assert not all_unique(iter(range(10)), key=key)
assert key.calls == [0, 1, 2, 3]
key = Modulo()
assert all_unique(iter([7, 8]), key=key)
assert key.calls == [7, 8]
assert not all_unique([-4, 4], key=NoTruthTest())
assert all_unique(iter([]), key=NoTruthTest())
assert all_unique(iter([[1], [2]]))
assert not all_unique(iter([[1], [1]]))
assert not all_unique([1, 3, 5], key=lambda x: x % 2)


def guarded():
    yield 'apple'
    yield 'Apricot'
    raise AssertionError('input was consumed beyond the first duplicate')


assert not all_unique(guarded(), key=lambda word: word[0].casefold())
"""


def main():
    case = Path(__file__).resolve().parent
    candidate = Path(sys.argv[1]).resolve()
    verify_files(case, candidate, mutable={'more_itertools/more.py'})
    result = subprocess.run(
        [sys.executable, '-IB', '-c', CHECKS, str(candidate)],
        cwd=candidate,
        capture_output=True,
        text=True,
        timeout=10,
    )
    return {
        'passed': result.returncode == 0,
        'details': result.stderr.strip(),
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
