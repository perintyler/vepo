"""Enumerate all successful supersets and intersect them."""
from itertools import combinations
from historybranchaugment_obligation_control import cases,support,demands


def minimum(n,d,a,ok):
    rest=set(range(1<<n))-a
    common=set(rest)
    for length in range(len(rest)+1):
        for xs in combinations(rest,length):
            if ok(n,d,a.union(xs)):
                common.intersection_update(xs)
    assert ok(n,d,a|common)
    return common


def run(where,build=False):
    for raw in [False,True]:
        count=0
        for d,a in cases(3):
            extra=minimum(3,d,a,lambda n,x,y:support(n,x,y,raw))
            assert extra==demands(3,d,raw)-a
            count+=1
        print(count,"least extensions, raw",raw)
