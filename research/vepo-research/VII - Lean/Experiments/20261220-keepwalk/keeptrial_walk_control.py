"""Exhaust finite reachable layers until repetition, comparing lengths exactly."""
from itertools import product
from keeptrial_controls import execute


def layers(es,x):
    seen=set()
    layer=frozenset([x])
    while layer not in seen:
        seen.add(layer)
        yield layer
        layer=frozenset(b for a,b in es if a in layer)


def same(es,gs,x):
    a=b={x}
    seen=set()
    while frozenset(a) not in seen:
        seen.add(frozenset(a))
        a={j for i,j in es if i in a}
        b={j for i,j in es+gs if i in b}
        if a!=b:
            return False
    return True


def run(where,build=False):
    pairs=list(product(range(3),repeat=2))
    count=good=novel=0
    for bits in product([0,1],repeat=len(pairs)):
        es=[p for p,t in zip(pairs,bits) if t]
        for edge in pairs:
            a,b=edge
            closed=all(a not in layer or any((z,b) in es for z in layer)
                       for layer in layers(es,0))
            assert closed==same(es,[edge],0)
            count+=1
            good+=closed
            novel+=closed and edge not in es and any(a in w for w in layers(es,0))
    assert novel>0
    assert not same([(0,1)],[(1,1)],0)
    assert same([(0,1)],[(3,4),(4,0)],0)
    src="""#eval do
  IO.println ((WalkLayers.compare [(0,1)] [(0,1),(1,1)] [0,1]).isNone)
  IO.println ((WalkLayers.compare [(0,1)] [(0,1),(1,2)] [0,2]).isNone)
"""
    assert execute(where,src)==["true","false"]
    print(count,"updates,",good,"unchanged,",novel,"new edges on reachable sources and unchanged lengths")
    print("self loop adds lengths but preserves class, new reachable visible endpoint breaks it")
