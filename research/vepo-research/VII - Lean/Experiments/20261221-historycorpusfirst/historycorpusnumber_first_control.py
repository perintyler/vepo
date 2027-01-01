"""Check equivalence only where the comparator is promised exact."""
from itertools import product


def number(ts,f):
    hits=[x for x,b in ts if b]
    return tuple(next((i for i,x in enumerate(hits) if f[x]==f[y]),len(hits))
                 for y in range(len(f)))


def faithful(ts,f,r):
    return all((f[x]==f[y])==(r[x]==r[y]) for x,b in ts if b for y,_ in ts)


def run(where,build=False):
    ts=[(0,1),(0,1),(1,1),(2,0),(3,0)]
    f=tuple(range(4))
    assert number(ts,f)==(0,2,3,3)
    assert faithful(ts,f,(0,2,3,3))
    assert not faithful(ts,f,(0,2,2,3))
    assert number([(0,0),(1,0)],f)==(0,0,0,0)
    print("first numbers can skip indices and collapse nondemanded entries")
