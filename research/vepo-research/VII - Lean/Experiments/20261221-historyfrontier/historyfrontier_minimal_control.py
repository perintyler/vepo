"""Non-strict order, strict descent and masked failures."""
from itertools import product


def minimal(bad,le):
    return {x for x in bad if all(not le(y,x) or le(x,y) for y in bad)}


def run(where,build=False):
    xs=range(3)
    pairs=list(product(xs,repeat=2))
    sets=[{x for x,v in zip(xs,bits) if v} for bits in product([0,1],repeat=3)]
    checked=0
    for bits in product([0,1],repeat=9):
        rel={p for p,v in zip(pairs,bits) if v}
        def le(x,y):
            return (x,y) in rel
        if any(le(x,y) and le(y,z) and not le(x,z) for x,y,z in product(xs,repeat=3)):
            continue
        for bad,hidden in product(sets,repeat=2):
            if hidden<=bad and all(not le(y,x) or y in hidden for x in hidden for y in bad):
                assert bool(hidden)==bool(hidden&minimal(bad,le))
                checked+=1
    assert minimal({1,2},lambda x,y: True)=={1,2}
    print(checked,"transitive relation controls")
