from paired_costs import Costs,shift,FORBIDDEN,ZERO
from engine194 import W,inputs
from functools import cache

def marginal(d,root):
    @cache
    def rec(i,t):
        W.charge('row',1)
        if rec.cache_info().currsize>249900:raise OverflowError('row')
        if t==1:return 0,FORBIDDEN
        if i==d.size:return 1,ZERO
        row=[]
        widths=set()
        for j in (0,2):
            total=0
            subtotal=ZERO
            for k in (j,j+1):
                c,v=d._child(t,i,k)
                n,h=rec(i+1,v)
                if n:
                    subtotal=d._add(subtotal,shift(h,n*c))
                    total+=n
            if total:widths.add(total)
            row.extend([subtotal if total else FORBIDDEN]*2)
        assert len(widths)==1
        return widths.pop(),d._make(i,row)
    n,h=rec(0,root[1])
    rec.cache_clear()
    return n,shift(h,n*root[0])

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
    d=Costs(p,W)
    H=d.distances(p)
    before=d.entries,len(d.edges)
    n,a=marginal(d,d.direct)
    assert d.maximum[a[1]]==0
    m,h=marginal(d,H)
    size,total,k,z=profile(d,h)
    assert size==n==m
    vals=(n,total,k,z,h[0],at(d,h,0),at(d,h,sum(p)),a[0],h[0]+d.maximum[h[1]])
    return d,h,vals,(*before,d.entries,len(d.edges))
