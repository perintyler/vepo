from weave420 import *

def outside_only(curves,ids):
    L=Lim()
    r=[0]
    for i,c in enumerate(curves):
        if i not in ids:
            r=conv(r,c,L)
    return r

def group(ts,k):
    return next(i for i,(t,_) in enumerate(ts) if t.k==k)

def adjacent(D):
    children=defaultdict(list)
    for y in D:
        for b in onebits(y):
            if y^b in D:children[y^b].append(y)
    return children
