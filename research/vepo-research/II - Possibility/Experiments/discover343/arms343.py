from unit342 import *
def additions(P,d,n,L,w):
    extra=set()
    for v in P:
        w.charge("forced",len(P))
        t=frozenset(u for u in P if (d[2*n+u]>>v)&1)
        assert v in t
        if len(t)>1 and files(t,L)<=8:extra.add(t)
    return extra
