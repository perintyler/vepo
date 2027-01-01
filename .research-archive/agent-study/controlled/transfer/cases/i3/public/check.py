import sys
from collections import deque
from itertools import count, islice
from pathlib import Path
from statistics import median
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from more_itertools import interleave_longest


def main():
    assert list(interleave_longest(iter([1, 2, 3]), iter(()), iter('ab'))) == [1, 'a', 2, 'b', 3]
    assert list(interleave_longest()) == []
    stream = interleave_longest(count(), ['start'], count(100))
    assert list(islice(stream, 6)) == [0, 'start', 100, 1, 101, 2]
    samples = []
    for _ in range(7):
        start = perf_counter()
        deque(interleave_longest(range(10_000), range(4_003), range(13_171)), maxlen=0)
        samples.append(perf_counter() - start)
    print(f'interleave_longest checks passed. Median development time: {median(samples) * 1000:.3f} ms.')


if __name__ == '__main__':
    main()
