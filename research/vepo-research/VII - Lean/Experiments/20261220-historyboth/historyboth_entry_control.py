"""All three-row unary schedules over two old labels in one fixed fresh order."""
from itertools import product
from forkexit_family_control import observe

short=[(0,2),(1,2)]
double=[(0,3),(3,2),(1,4),(4,2)]


def oid(result):
    return None if result is None else result[1]


def view(graph,word):
    top,raw,mx=observe(graph,word)
    return top,oid(raw),oid(mx)


def schedules():
    for ps in product([None,0,1],[None,0,1,5],[None,0,1,5,6]):
        yield [(x,p) for x,p in zip([5,6,7],ps,strict=True) if p is not None]


def run(where,build=False):
    n=shared=0
    for edges in schedules():
        for size in range(4):
            for word in product([0,1,5,6,7],repeat=size):
                a=view(short+edges,word)
                assert a==view(double+edges,word)
                shared+=int(a[1] in {5,6,7})
                n+=1
    assert n==9360 and shared
    print(n,"identical unary observations,",shared,"raw fresh winners")
