import json
import subprocess
import sys
from pathlib import Path



CHECKS = """
import sys
from datetime import date, timedelta
from fractions import Fraction

sys.path.insert(0, sys.argv[1])
from more_itertools import numeric_range


large = 10**27
pairs = (
    ((0, large, 4), (0, large - 3, 4)),
    ((large, 0, -4), (large, 3, -4)),
    ((-large, large, 5), (-large, large - 4, 5)),
    ((0, large, 3), (0, large, 5)),
    ((0, large, 1), (1, large + 1, 1)),
    ((4, 4, -1), (10, 2, 1)),
    ((4, 5, 3), (4, 6, 4)),
)
for left, right in pairs:
    a = numeric_range(*left)
    b = numeric_range(*right)
    assert (a == b) == (range(*left) == range(*right))
    assert (b == a) == (a == b)
    assert hash(a) == hash(range(*left))
    assert hash(b) == hash(range(*right))
    if a == b:
        assert {a: 'key'}[b] == 'key'

huge = numeric_range(10, large, 11)
assert huge != numeric_range(10, 32, 11)
assert huge != (10, 21)
assert huge == huge
try:
    len(huge)
except OverflowError:
    pass
else:
    raise AssertionError('len() should still reject values above sys.maxsize')

assert numeric_range(Fraction(0), Fraction(1), Fraction(1, 3)) == numeric_range(
    Fraction(0), Fraction(5, 6), Fraction(1, 3)
)
day = date(2026, 12, 18)
assert numeric_range(day, day + timedelta(days=10), timedelta(days=2)) == numeric_range(
    day, day + timedelta(days=9), timedelta(days=2)
)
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
