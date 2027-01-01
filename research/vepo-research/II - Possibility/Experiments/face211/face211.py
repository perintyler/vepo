from transform210 import *
from transform210 import _cut
from atomic_groups import union
from itertools import product

def face(g,gains,w):
    rules=[(-b.bit_length(),j.bit_length())for b,row in g.pred.items()for j in bits(row)]
    flow=Flow()
    score,on,adj,pending=_cut(gains,rules,0,0,flow)
    assert not pending
    n=len(gains)
    reach=[]
    for i,row in enumerate(adj):
        w.charge("arcs",len(row))
        reach.append((1<<i)|union(1<<j for j,c,_ in row if c))
    for i in range(n+2):
        w.charge("closure",n+2)
        for j in range(n+2):
            if reach[j]>>i&1:reach[j]|=reach[i]
    off=sum(1<<j for j in range(n)if reach[j]>>(n+1)&1)
    assert reach[n]==on|(1<<n) and not on&off
    groups={}
    for b in bits(g.universe&~(on|off)):
        h=reach[b.bit_length()-1]
        groups[h]=groups.get(h,0)|b
    return score,on,off,[m for m in groups.values() if m&(m-1)],flow.arc_visits

def choices(g,on,off,C,w):
    if len(C)>12:raise OverflowError("blocks")
    for row in product(range(2),repeat=len(C)):
        w.charge("choices",1,4096)
        a=on|union(m for m,j in zip(C,row)if j)
        c=off|union(m for m,j in zip(C,row)if not j)
        w.charge("frontier",len(g.ids)*2)
        if any(g.pred[b]&c for b in bits(a)):continue
        yield sum(b for b in bits(a)if not g.succ[b]&a),sum(b for b in bits(c)if not g.pred[b]&c)

def minimum(d,left,right):
    @cache
    def visit(t,u,k):
        if t==u:return min(k,0),t
        if d.maximum[t]<=k:return 0,t
        if d.maximum[u]<=-k:return k,u
        d._charge()
        i=min(d.level[t],d.level[u])
        row=[]
        for j in range(4):
            a,b=d._child(t,i,j)
            c,e=d._child(u,i,j)
            row.append(shift(visit(b,e,k+c-a),a))
        return d._make(i,row)
    h=shift(visit(left[1],right[1],right[0]-left[0]),left[0])
    visit.cache_clear()
    return h

class Total(Unary):
    def _direct(self,upper,lower):return ZERO

def solve(g,gains,w):
    s,a,c,C,visits=face(g,gains,w)
    d=Total(g.pred,w)
    h=None
    candidates=set()
    for A,B in choices(g,a,c,C,w):
        ref=ZERO
        for b in reversed(d.order):
            if b&(A|B):
                v=int(bool(b&A))
                ref=d._make(d.position[b],[shift(ref,v)]*2+[shift(ref,1-v)]*2)
        h=ref if h is None else minimum(d,h,ref)
        for v,T,G in ((0,g.succ,B),(1,g.pred,A)):
            for b,m in T.items():
                w.charge("effects",1)
                if ((b|m)&G).bit_count()>=2:candidates.add((b|m,v,1))
    d.work.charge("moves",len(candidates))
    root=d.close(h,sorted(candidates,key=lambda t:(-t[0].bit_count(),t)))
    return d,root,(s,a,c,C,visits)

def equivalent(d,h,e,q):
    assert d.order==e.order
    @cache
    def check(i,t,u,delta):
        if u==1:return 0
        if i==e.size:
            assert delta==0
            return 1
        d.work.charge("compare",1,200000)
        total=0
        for j in (0,2):
            x,p=d._child(t,i,j)
            y,r=e._child(u,i,j)
            total+=check(i+1,p,r,delta+x-y)
        return total
    n=check(0,h[1],q[1],h[0])
    check.cache_clear()
    return n
