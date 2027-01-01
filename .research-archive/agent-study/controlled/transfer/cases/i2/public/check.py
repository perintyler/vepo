import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from more_itertools import numeric_range


def main():
    end = 2 * sys.maxsize + 7
    first = numeric_range(0, end)
    second = numeric_range(0, end)
    assert first == second
    assert {first: 'present'}[second] == 'present'
    assert numeric_range(0, 3) != numeric_range(1, 3)
    print('numeric_range checks passed.')


if __name__ == '__main__':
    main()
