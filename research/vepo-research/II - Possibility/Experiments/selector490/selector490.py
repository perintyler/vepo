from lean475 import *
from spelling_roots import polynomial

class DD:
    def __init__(self,order,L):
        self.L=L
        self.order=order
        self.rank={k:i for i,k in enumerate(order)}
        self.nodes=[None]
        self.index={}
        self.memo={}
        self.extreme={}
    def limit(self,a,which):
        q,z=a
        return z+(self.extreme[q][which] if q>0 else 0)
    def branch(self,k,lo,hi):
        if lo==hi:return lo
        a,w=lo
        b,v=hi
        rec=k,a,b,v-w
        if rec not in self.index:
            self.L.charge('records',1,400000)
            q=len(self.nodes)
            self.index[rec]=q
            self.nodes.append(rec)
            self.extreme[q]=min(self.limit(lo,0),self.limit(hi,0))-w,max(self.limit(lo,1),self.limit(hi,1))-w
        return self.index[rec],w
    def top(self,q):
        return self.rank[self.nodes[q][0]] if q>0 else len(self.order)
    def split(self,A,k,h):
        q,z=A
        if q<=0 or self.nodes[q][0]!=k:return A
        _,a,b,d=self.nodes[q]
        return (b,z+d) if h else (a,z)
    def apply(self,A,B,minimum):
        self.L.charge("apply",1)
        a,x=A
        b,y=B
        if minimum:
            if a==b:return a,min(x,y)
            if self.limit(A,1)<self.limit(B,0):return A
            if self.limit(B,1)<self.limit(A,0):return B
            if max(a,b)<=0:
                return min(A,B,key=lambda p:(p[1],-p[0]))
        else:
            if not a:return b,x+y
            if not b:return a,x+y
            assert max(a,b)>0
        if a>b:a,b,x,y=b,a,y,x
        offset=x if minimum else x+y
        diff=y-x if minimum else 0
        key=minimum,a,b,diff
        if key not in self.memo:
            self.L.charge('records',1,400000)
            k=self.order[min(self.top(a),self.top(b))]
            def child(h):
                return self.apply(self.split((a,0),k,h),self.split((b,diff),k,h),minimum)
            self.memo[key]=self.branch(k,child(0),child(1))
        q,z=self.memo[key]
        return q,z+offset
    def table(self,m,row,x=0):
        if not m:return 0,row[x]
        k=min(bits(m),key=self.rank.get)
        return self.branch(k,self.table(m^k,row,x),self.table(m^k,row,x|k))
    def one(self,m,x,A):
        # A single empty mask, all other assignments unchanged.
        if not m:return 0,0
        k=min(bits(m),key=self.rank.get)
        assert self.top(A[0])>=self.rank[k]
        def sub(h):
            C=self.split(A,k,h)
            return self.one(m^k,x,C) if bool(x&k)==bool(h) else C
        return self.branch(k,sub(0),sub(1))
    def build(self,M,S,mass,allow_empty):
        best=None
        for j in S:
            root=-1-j,mass
            terms=[self.table(m,row) for m,row in M.roots[j]]
            for u in sorted(terms,key=lambda p:-self.top(p[0])):
                root=self.apply(root,u,False)
            best=root if best is None else self.apply(best,root,True)
        if allow_empty:
            a=reduce(or_,(a for a,b in M.logic.values()),0)
            b=reduce(or_,(b for a,b in M.logic.values()),0)
            assert a|b==M.optional
            if not a&b:best=self.one(M.optional,a,best)
        return best
    def value(self,A,x):
        q,z=A
        while q>0:
            k,a,b,d=self.nodes[q]
            q=b if x&k else a
            if x&k:z+=d
        return z,-1-q
    def live(self,A):
        seen=set()
        def rec(q):
            if q<=0 or q in seen:return
            seen.add(q)
            _,a,b,d=self.nodes[q]
            rec(a)
            rec(b)
        rec(A[0])
        return seen

def orders(M,S,L):
    scope=M.optional
    weights=Counter()
    freq=Counter()
    for i in S:
        for m,v in polynomial(M.roots[i],L).items():
            for k in bits(m):
                weights[k]+=abs(v)
                freq[k]+=1
    raw=list(bits(scope))
    return [raw,sorted(raw,key=lambda k:-freq[k]),sorted(raw,key=lambda k:-weights[k])]

def verify(t,M,S,d,A,L):
    s=M.optional
    rng=Random(490)
    X=subsets(s) if s.bit_count()<=10 else [0,s]+[rng.getrandbits(s.bit_length())&s for _ in range(100)]
    for x in X:
        L.charge("test",1,400000)
        L.charge("terms",sum(len(M.roots[i]) for i in S))
        result=min((t.mass+sum(z[x&m] for m,z in M.roots[j]),j) for j in S) if keys(t,M.logic,x) else (0,-1)
        assert d.value(A,x)==result

def main():
    W,A=Work(),Work()
    names,data0,fixed,C,ts=lazydata(sys.argv[1],W)
    models={n:make(t,C,W) for n,t in ts.items()}
    menus={n:select(M,A) for n,M in models.items()}
    print('discovery',dict(W),dict(A),flush=True)
    for method in range(3):
        L=Work()
        total=0
        try:
            for n,t in ts.items():
                M,S=models[n],menus[n]
                d=DD(orders(M,S,L)[method],L)
                root=d.build(M,S,t.mass,not t.fixed)
                live=d.live(root)
                total+=len(live)
                print('length',method,n,len(S),M.optional.bit_count(),len(live),len(d.index),len(d.memo),max((abs(d.nodes[q][-1]) for q in live),default=0),flush=True)
                verify(t,M,S,d,root,L)
            print('total',method,total,flush=True)
        except OverflowError as e:print('cap',method,n,str(e))
        finally:print(dict(L))
if __name__=='__main__':main()
