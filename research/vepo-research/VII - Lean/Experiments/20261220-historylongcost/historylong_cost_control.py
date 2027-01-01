"""Test all two-candidate cost sets with a threshold and a variable endpoint."""
from itertools import combinations,product


def best(a,b):
    return min([(n,i) for i,costs in enumerate((a,b)) for n in costs],default=(None,None))[1]


def run(where,build=False):
    opts=[set(c) for n in range(5) for c in combinations(range(4),n)]
    count=0
    for a,b,c in product(opts,repeat=3):
        if a<={0,1} and bool(b)==bool(c) and b&{0,1}==c&{0,1}:
            assert best(a,b)==best(a,c)
            assert best(b,a)==best(c,a)
            count+=2
    assert best({3},{2})!=best({3},{3})
    assert best(set(),set())!=best(set(),{2})
    assert best({1},{0})!=best({1},{1})
    print(count,"stable cost tables, separate failures without rival bound, presence or low costs")
