"""Bounded adversary over two disjoint questions and all adaptive branches."""
from functools import cache
from itertools import product
from forknoise_controls import execute


@cache
def possible(state,e,n):
    # Remaining flips for the reference, deletion, and added-parent rival.
    if state[0]<0 or max(state[1:])<0:
        return True
    if n==0 or (e and not possible(state,e-1,n-1)):
        return False
    for p in [(1,1,1),(1,0,1),(1,1,0)]:
        if all(possible(tuple(f-(b!=v) for v,f in zip(p,state)),e,n-1) for b in (0,1)):
            return True
    return False


def run(where,build=False):
    src="#eval do\n"
    want=[]
    for f,e in product(range(4),range(3)):
        n=3*f+e+2
        assert not possible((f,f,f),e,n-1)
        assert possible((f,f,f),e,n)
        src+=f"  IO.println (priceA 2 {f} {e})\n"
        want.append(str(n))
    print(want,possible.cache_info().currsize)
    assert execute(where,src)==want
