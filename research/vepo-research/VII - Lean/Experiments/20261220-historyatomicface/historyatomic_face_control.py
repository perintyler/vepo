"""Separate the roles of filtered sources and raw targets."""
from itertools import combinations_with_replacement
from historycover_law_control import faces,images,ratio


def matches(u,v):
    return any(ratio(t,v) for r in faces(u) for t in images(r,sorted(set(v))))


def run(where,build=False):
    assert matches([0,1,2],[0,1])
    assert not any(ratio(t,[0,1]) for t in images([0,1,2],[0,1]))
    words=[w for k in range(2,6) for w in combinations_with_replacement(range(3),k)
           if len(set(w))>=2]
    good=0
    for u in words:
        for v in words:
            raw=matches(u,v)
            assert raw==all(matches(u,r) for r in faces(v))
            good+=raw
    print(len(words)**2,"ordered implications tested,",good,"covered")
