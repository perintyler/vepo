from corridor330 import *
def sides(C,reverse):
    for c in C:
        A={-i for i in c if i<0}
        B={i for i in c if i>0}
        yield (B,A) if reverse else (A,B)
def required(V,C,L,reverse,star=False):
    w=Work()
    G={i:set()for i in V}
    for A,B in sides(C,reverse):
        if len(A)!=1 or not A<=V:continue
        opts=B&V
        assert opts
        if star or len(opts)==1:
            w.charge('arcs',len(opts),1000000)
            G[next(iter(A))].update(opts)
    return max(sizes(G,L,w),default=(0,0))
def lower(X,V,C,L):
    return required(X,C,L,False),required(V-X,C,L,True)
