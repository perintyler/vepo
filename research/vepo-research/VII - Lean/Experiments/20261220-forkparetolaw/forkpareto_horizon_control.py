"""Validate the effective pure-word horizon using separate scoring."""
from itertools import combinations_with_replacement,permutations
from forkpareto_inputs_control import batch,observe
from range_order_control import answer
from forktoll_maxima_control import chain


def run(where,build=False):
    ids=[2,4,6]
    i=3
    model=[(x,i) for x in ids]
    ((ok,ext,w,mx),)=batch(where,[(ids,model,14,i,5)])
    assert ok and len(w)==8
    optional=model+[(2,0),(4,0),(6,0),(2,4),(4,2)]
    cases=[[e for j,e in enumerate(optional) if mask>>j&1] for mask in range(256)]
    cases.extend(model+chain(x,y,7,k) for x,y in permutations(ids,2) for k in [4,5,6])
    words=[u for n in range(2,7) for u in combinations_with_replacement(ids,n)]
    ref=[answer(model,u) for u in words]
    good=0
    for es in cases:
        m,a,b=observe(ext+es,w)
        assert m==mx
        accepted=a[1]==b[1]==i
        assert accepted==([answer(es,u) for u in words]==ref)
        good+=accepted
    print(len(cases),len(cases)*len(words),"scores through length six",good,"passes")
