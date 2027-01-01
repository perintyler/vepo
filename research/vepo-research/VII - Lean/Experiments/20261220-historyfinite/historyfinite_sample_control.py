"""Extract samples on all small policy and test families."""
from itertools import product


def run(where,build=False):
    trials=0
    for p in range(16):
        for tests in product(range(16),repeat=3):
            sub=0
            for mask in tests:
                bad=p&mask
                sub|=bad & -bad
            assert not (sub&~p) and sub.bit_count()<=len(tests)
            assert [bool(p&m) for m in tests]==[bool(sub&m) for m in tests]
            trials+=1
    # A stronger query can separate the whole policy from every smaller one at once.
    assert all(q.bit_count()<4 for q in range(15))
    print(trials,"samples with identical replies, cardinality threshold outside universal tests")
