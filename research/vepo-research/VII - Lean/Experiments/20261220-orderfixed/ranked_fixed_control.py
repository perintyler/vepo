"""Directly enumerate compatible panels on small rank layouts."""
from itertools import combinations
from ranked_shape_control import cols


def layouts():
    for length in [2,3,4]:
        for ids in combinations(range(6),length):
            hidden=[x for x in range(7) if x not in ids]
            yield list(ids),hidden
            yield list(ids),hidden[:-1]


def run(where,build=False):
    checked=0
    for ids,xs in layouts():
        tests=sorted(cols(ids,xs))
        n=len(xs)
        assert all(len(set(zip(*pair)))<4 for pair in combinations(tests,2))
        best=n
        for k in range(n):
            for qs in combinations(tests,k):
                checked+=1
                classes={tuple(q[i] for q in qs) for i in range(n)}
                assert len(classes)<=k+1
                if len(classes)==n:
                    best=min(k,best)
        assert best==n-1
    free=[(0,0,1,1),(0,1,0,1)]
    assert len(set(zip(*free)))==4
    print(checked,"fixed panels, crossing control separates four rows in two questions")
