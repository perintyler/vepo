"""Evaluate bounded agreement and distinguish it from unrestricted membership."""
from itertools import permutations
from forkskew_inputs_control import batch,observe
from forkexit_family_control import distances
from forkdual_root_control import member
from forktoll_maxima_control import chain


def run(where,build=False):
    ids=[2,4,6]
    i=3
    g=[(x,i) for x in ids]
    c=5
    ((ok,ext,w,mx),)=batch(where,[(ids,g,13,i,c)])
    assert ok
    cases=[g+chain(x,y,7,k) for x,y in permutations(ids,2) for k in range(c+1)]
    # Return from i through four more hidden ranks, possible only with a cycle.
    cycle=g+chain(i,2,7,c-1)
    assert not member(ids,cycle,i)
    cases.append(cycle)
    optional=g+[(2,0),(4,0),(6,0),(2,4),(4,2),(3,2)]
    cases.extend([e for j,e in enumerate(optional) if mask>>j&1] for mask in range(512))
    passes=0
    for es in cases:
        direct=all((x,i) in es for x in ids)
        pair=any(sum((x,y) in es for x in ids)>=2 for y in range(i) if y not in ids)
        close=any(distances(es,x).get(y,c+1)<=c for x,y in permutations(ids,2))
        top,a,b=observe(ext+es,w)
        assert top==mx
        good=a[1]==b[1]==i
        assert good==(direct and not pair and not close)
        passes+=good
        if es==cycle:
            assert good
    print(len(cases),"cases",passes,"bounded passes including the out-of-domain cycle")
