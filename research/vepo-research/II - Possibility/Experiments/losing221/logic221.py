from test219 import *
from guarded_reach import Diagram
from bisect import bisect_right,insort
from collections import defaultdict

def branch(d,t,i):
    k,x,y=d.nodes[t]
    assert k>=i
    return (x,y) if k==i else (t,t)

def threshold(d,domain,weights,w):
    # Exact attainable extrema per feasible suffix.
    inf=float("inf")
    @cache
    def bounds(t,i):
        if i>d.n:return 0,0
        w.charge("extrema",1,200000)
        v=[(b*weights[i-1],bounds(u,i+1))for b,u in enumerate(branch(d,t,i))if u]
        return min(c+a for c,(a,_)in v),max(c+b for c,(_,b) in v)
    memo=defaultdict(list)
    def rec(t,i,r):
        if not t:return -inf,inf,0
        a,b=bounds(t,i)
        if b<r:return b+1,inf,0
        if a>=r:return -inf,a,t
        rows=memo[t,i]
        j=bisect_right(rows,(r,inf,inf))
        if j and r<=rows[j-1][1]:return rows[j-1]
        w.charge('threshold',1,200000)
        delta=weights[i-1]
        x,y=branch(d,t,i)
        l,h,A=rec(x,i+1,r)
        p,q,B=rec(y,i+1,r-delta)
        row=(max(l,p+delta),min(h,q+delta),d.make(i,A,B))
        assert row[0]<=r<=row[1]
        w.charge('shifts',len(rows)-j)
        rows.insert(j,row)
        return row
    z=rec(domain,1,1)[2]
    memo.clear()
    bounds.cache_clear()
    return z

def feasible(d,sigs,w):
    # Every positive bit must have a witnessing signature contained in z.
    F=1
    for i in range(d.n,0,-1):
        b=1<<(i-1)
        options=set()
        for m in sorted(sigs,key=lambda m:(m.bit_count(),m)):
            if not b&m:continue
            w.charge("essential",len(options))
            if not any(not p&~m for p in options):options.add(m^b)
        clause=d.literal(-i)
        for s in sorted(options):
            clause=d.apply(clause,d.cube(s,s),True)
        F=d.apply(F,clause)
    return F

def volume(d,t):
    @cache
    def rec(i,t):
        if t<2:return t<<(d.n+1-i)
        k,l,r=d.nodes[t]
        return (rec(k+1,l)+rec(k+1,r))<<(k-i)
    z=rec(1,t)
    rec.cache_clear()
    return z
class Model:
    def __init__(self,n,g,R,w,order=None):
        self.w=w
        self.n=n
        self.B=prepare(g,[r[:4]for r in R],n,w)[0]
        self.T=varying(R,self.B)
        labels=sorted({p for r in self.T for p in r[:2]if p})
        self.labels=sorted(labels,key=lambda p:-p.bit_count()) if order is None else order(labels,self.T,self.B)
        self.orig=[labels.index(p)for p in self.labels]
        self.sig={}
        w.charge("sig",len(labels)*n)
        for i in range(n):
            m=self.hit(1<<i)
            if m:self.sig.setdefault(m,1<<i)
        self.d=d=Diagram(len(labels))
        self.all=(1<<d.n)-1
        self.F=feasible(d,self.sig,w)
        w['feas_nodes']=len(d.nodes)
        self.vol=volume(d,self.F)
        self.fees=[]
        for x in self.B:
            charge=Counter()
            for a,b,c,y in self.T:charge[b if x&y else a]+=c
            self.fees.append([charge[p] for p in self.labels])
        self.loss=[]
        for i,a in enumerate(self.fees):
            lose=0
            for j,b in enumerate(self.fees):
                if i!=j:
                    h=threshold(d,self.F,[x-y for x,y in zip(a,b)],w)
                    lose=d.apply(lose,h,True)
            self.loss.append(lose)
    def hit(self,m):return sum(1<<i for i,z in enumerate(self.labels)if z&m)
    def batch(self,m):
        self.w.charge("batch",len(self.sig))
        x=union(i for p,i in self.sig.items()if not p&~m)
        assert self.hit(x)==m
        return x
    def audit(self,m):
        b=self.batch(m)
        costs=[value([(a,q,c,y,0)for a,q,c,y in self.T],x,b)for x in self.B]
        return sum(1<<i for i,v in enumerate(costs)if v==min(costs))
if __name__=='__main__':
    for t,n,g,R,c in fixtures():
        w=Work()
        try:
            A=Model(n,g,R,w)
            print(t,A.vol,len(A.d.nodes),len(A.d.ops),[volume(A.d,t)for t in A.loss],w,flush=True)
        except OverflowError as exc:print('stop',t,exc,w)
