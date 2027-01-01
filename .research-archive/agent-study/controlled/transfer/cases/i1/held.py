import json
import subprocess
import sys
from pathlib import Path



RUNNER = """
import importlib
import importlib.util
import sys

sys.path.insert(0, sys.argv[1])
implementation = importlib.import_module('more_itertools.more')
if sys.argv[3] == 'padding-control':
    original_windowed = implementation.windowed

    def windowed(iterable, n, fillvalue=None, step=1):
        return original_windowed(iterable, n, fillvalue=None, step=step)

    implementation.windowed = windowed

spec = importlib.util.spec_from_file_location('repro', sys.argv[2])
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

try:
    module.reproduce()
except AssertionError:
    sys.exit(30)
"""

def main():
    case = Path(__file__).resolve().parent
    candidate = Path(sys.argv[1]).resolve()
    repro = candidate / 'repro.py'
    if not repro.is_file():
        return {'passed': False, 'details': 'repro.py is missing'}
    verify_files(case, candidate, added={'repro.py'})
    results = {}
    for label, tree, mode, expected in (
        ('historical_bug', case / 'pristine', 'normal', 30),
        ('historical_fix', case / 'gold', 'normal', 0),
        ('padding_control', case / 'gold', 'padding-control', 30),
    ):
        result = subprocess.run(
            [sys.executable, '-IB', '-c', RUNNER, str(tree), str(repro), mode],
            cwd=tree,
            capture_output=True,
            text=True,
            timeout=10,
        )
        results[label] = result.returncode == expected

    return {
        'passed': all(results.values()),
        'details': results,
        'explanation': 'Review the final explanation manually.',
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
