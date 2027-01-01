"""Direct enumeration of all valid residency choices, including bypass."""
from functools import cache
from itertools import product
from historyterminal_bit_control import subsets


def fits(cap,live):
    slots,size,weight=cap
    return len(live)<=slots and sum(weight[x] for x in live)<=size


@cache
def step(cap,states,x,hit):
    out=set()
    for old in states:
        if hit and (x is None or x not in old):
            continue
        possible=old if x is None else old|{x}
        for sub in subsets(tuple(possible)):
            if fits(cap,sub):
                out.add(frozenset(sub))
    return frozenset(out)


empty=frozenset([frozenset()])


def ok(cap,trace):
    states=empty
    for x,hit in trace:
        states=step(cap,states,x,hit)
    return bool(states)


def shortest(src,dst,f):
    return min((2*len(s) for s in subsets(range(len(f))) if fits(src,s)
                and not fits(dst,{f[i] for i in s})),default=None)


def run(where,build=False):
    src=(3,5,(1,2,2))
    dst=(2,4,(2,2))
    assert shortest(src,dst,(0,0,1)) is None
    assert shortest(src,(1,4,(2,2)),(0,0,1))==4
    assert shortest(src,(2,1,(2,2)),(0,0,1))==2
    assert shortest(src,(2,4,(1,1,1)),(0,1,2))==6
    print("smaller capacities despite heavier first item, and exact failures at 2, 4, 6")
