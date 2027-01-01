"""Compute maxima under supply for families of already normalized profiles."""
from historyrefine_policy_control import covers


pool=[(1,1),(1,2),(1,3),(1,1,1),(1,1,2),(1,2,2)]


def maxima(ps):
    return {v for v in ps if not any(covers(u,v) for u in ps-{v})}


def families():
    return [{v for i,v in enumerate(pool) if mask>>i&1} for mask in range(1<<len(pool))]


def apart(xs,ys):
    return all(not covers(u,v) and not covers(v,u) for u in xs for v in ys)


def run(where,build=False):
    additive=lost=0
    for x in families():
        for y in families():
            a,b=maxima(x),maxima(y)
            r=maxima(x|y)
            assert r==maxima(a|b)
            assert (len(r)==len(a)+len(b))==apart(a,b)
            if apart(a,b):
                additive+=1
            elif not x&y:
                lost+=1
    assert lost>0
    print("4096 unions,",additive,"additive,",lost,"disjoint with a saving")
