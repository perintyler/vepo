"""Compare projected faces and primitive positive multiplicities."""
from itertools import combinations_with_replacement
from math import gcd
from historyinterface_cap_control import project,profile


def words(k,d):
    for n in range(2,d+1):
        for w in combinations_with_replacement(range(k),n):
            if len(set(w))>=2:
                yield w


def required(k,d):
    b=min(k,d)
    if b<2:
        return set()
    if k>=d:
        return {(1,)*d}
    return {p for p in combinations_with_replacement(range(1,d-k+2),k)
            if sum(p)<=d and gcd(*p)==1 and p[0]!=p[-1]}


def realize(p):
    return [i for i,n in enumerate(p) for _ in range(n)]


def run(where,build=False):
    for k in range(5):
        for d in range(6):
            pool={profile(w) for w in words(k,d)}
            assert pool==project([list(range(d))],k)
            assert required(k,d)<=pool
    assert (1,1) in project([[0,1,2]],2)-project([[0,1,2]],2,raw=True)
    print("30 bounded pools agree with explicit projections, including degenerate cases")
