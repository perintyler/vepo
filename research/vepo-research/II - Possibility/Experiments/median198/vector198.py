from paired_costs import Costs,shift,FORBIDDEN,ZERO
from engine194 import W,inputs
from functools import cache

def at(d,H,x):
    c,t=H
    for i,b in enumerate(d.order):
        v,t=d._child(t,i,2*bool(x&b))
        c+=v
    return None if t==1 else c

def profile(d,H):
    @cache
    def scan(i,t):
        W.charge("scan",1)
        if t==1:return 0,0,0,0
        if i==d.size:return 1,0,1,0
        n=total=ties=0
        rep=None
        for j in (0,2):
            c,v=d._child(t,i,j)
            m,s,k,z=scan(i+1,v)
            n+=m
            total+=s+c*m
            if c==0 and k:
                ties+=k
                if rep is None:rep=z|(d.order[i] if j else 0)
        assert ties>0
        return n,total,ties,rep
    c,t=H
    n,s,k,z=scan(0,t)
    assert at(d,H,z)==c
    scan.cache_clear()
    return n,s+c*n,k,z
def score(p):
    d=Costs(p,Work())
    H=d.distances(p)
    before=d.entries,len(d.edges)
    n,a=marginal(d,d.direct)
    assert d.maximum[a[1]]==0
    m,h=marginal(d,H)
    size,total,k,z=profile(d,h)
    assert size==n==m
    vals=(n,total,k,z,h[0],at(d,h,0),at(d,h,sum(p)),a[0],h[0]+d.maximum[h[1]])
    return d,h,vals,(*before,d.entries,len(d.edges))

from collections import Counter
from order_blocks import Work

def marginal(d,root):
    @cache
    def width(i,t):
        if t==1:return 0
        if i==d.size:return 1
        vals={sum(width(i+1,d._child(t,i,k)[1]) for k in (j,j+1)) for j in (0,2)}
        vals.discard(0)
        assert len(vals)==1
        return vals.pop()
    terms=0
    @cache
    def reduce_row(i,weights):
        nonlocal terms
        if i==d.size:return ZERO
        W.charge("row",1)
        terms+=len(weights)
        if terms>4000000 or reduce_row.cache_info().currsize>249900:raise OverflowError("vector")
        W.charge("terms",len(weights)*4)
        row=[]
        for j in (0,2):
            nodes=Counter()
            cost=0
            for t,m in weights:
                for k in (j,j+1):
                    c,u=d._child(t,i,k)
                    if u!=1:
                        cost+=c*m*width(i+1,u)
                        nodes[u]+=m
            out=shift(reduce_row(i+1,tuple(sorted(nodes.items()))),cost) if nodes else FORBIDDEN
            row.extend([out,out])
        return d._make(i,row)
    n=width(0,root[1])
    out=shift(reduce_row(0,((root[1],1),)),n*root[0])
    reduce_row.cache_clear()
    width.cache_clear()
    return n,out
