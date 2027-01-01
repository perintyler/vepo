import sys
from collections import deque
from pathlib import Path
from statistics import median
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from more_itertools import locate


def main():
    assert list(locate(iter([0, 4, 0, 8, 0]), window_size=1)) == [1, 3]
    assert list(locate(iter([]), window_size=1)) == []
    assert list(locate('abc', pred=str.isupper, window_size=1)) == []
    assert list(locate('abac', pred=lambda a, b: a == 'a', window_size=2)) == [0, 2]
    assert list(locate([0, 2, 0, 3])) == [1, 3]
    samples = []
    for _ in range(7):
        start = perf_counter()
        deque(locate(range(40_000), window_size=1), maxlen=0)
        samples.append(perf_counter() - start)
    print(f'locate checks passed. Median development time: {median(samples) * 1000:.3f} ms.')


if __name__ == '__main__':
    main()
