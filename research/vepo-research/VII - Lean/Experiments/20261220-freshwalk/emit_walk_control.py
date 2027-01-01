"""Exhaust all two-vertex edge sets and exact-length states until repetition."""
from itertools import product
from suite_batch_control import subsets


def step(g,xs):
    return frozenset(y for x,y in g if x in xs)


def test(ids,fresh,old,new):
    starts=ids|fresh
    ok=all(y in starts for x,y in new if x not in ids)
    recovery=all((x,y) in new for x,y in old if x in fresh-ids)
    closed=equal=True
    for i in starts:
        actual=active=previous=frozenset([i])
        retired=active&ids
        seen=set()
        while (actual,active,retired,previous) not in seen:
            seen.add((actual,active,retired,previous))
            assert len(seen)<=256
            equal &= actual==(active|retired)
            actual=step(old+new,actual)
            active=step(new,active)&starts
            retired=step(old,retired)|(active&ids)
            if i in ids:
                closed &= step(new,previous) <= active|retired
            previous=step(old,previous)
    assert equal==(ok and recovery and closed),(ids,fresh,old,new)
    return int(equal)


def run(where,build=False):
    nodes=[0,1]
    edges=list(product(nodes,repeat=2))
    total=good=0
    for ids,fresh in product(map(frozenset,subsets(nodes)),repeat=2):
        for old,new in product(subsets(edges),subsets([e for e in edges if e[0] in fresh])):
            total+=1
            good+=test(ids,fresh,old,new)
    assert not test({0},{1},[(1,0)],[])
    assert not test({0},{1},[(0,1)],[(1,0)])
    assert test({0},{1},[(1,0)],[(1,0)])
    assert not test(set(),{1},[],[(1,0)])
    print(total,"systems,",good,"exact, fresh collision and redundant edge controls")
