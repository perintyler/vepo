"""Exhaust independent threshold choices on small price intervals."""
from functools import cache
from itertools import product


def split(a,b):
    if a==b:
        yield [(a,b)]
    for i in range(a,b):
        yield [(a,i),(i+1,b)]


@cache
def possible(a,b,c,d,k):
    if a>d or c>b or (a==b and c==d):
        return True
    if not k:
        return False
    # On nonsingletons a proper cut refines a constant question.
    for l,r in product(split(a,b),split(c,d)):
        if all(possible(x,y,u,v,k-1) for (x,y),(u,v) in product(l,r)):
            return True
    return False


def run(where,build=False):
    for k,n in enumerate([1,2,4,9]):
        assert possible(1,n,1,n,k)
        assert not possible(1,n+1,1,n+1,k)
    print("exact unrestricted capacities 1,2,4,9",possible.cache_info())
