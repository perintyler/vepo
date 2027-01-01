from factorbuild614 import *
from math import prod
from preference_cores import simplify_units

class Query:
    def __init__(self,net,root,w,weights=None,on=(),off=()):
        weights=weights or {}
        on,off=set(on),set(off)
        assert all(net.scope[root]>>i&1 for i in set(weights)|on|off)
        self.net,self.root,self.work=net,root,w
        n=self.n=[0,1]
        val=self.val=[0,0]
        w.charge('evaluate',net.arcs+len(net.nodes))
        for op,args in net.nodes[2:]:
            if op=='lit':
                j,b=args
                n.append(int(j not in (off if b else on)))
                val.append(weights.get(j,0)*b)
            elif op=='and':
                val.append(sum(val[t] for t in args))
                n.append(prod(n[t] for t in args))
            else:
                score=max((val[t] for t in args if n[t]),default=0)
                n.append(sum(n[t] for t in args if val[t]==score))
                val.append(score)
        self.total=n[root]
        self.best=val[root] if self.total else None
    def select(self,k):
        assert 0<=k<self.total
        S=set()
        def visit(i,k):
            op,args=self.net.nodes[i]
            self.work.charge('select',1)
            if op=='lit':
                j,b=args
                if b:S.add(j)
            elif op=='and':
                for t in args:
                    k,h=divmod(k,self.n[t])
                    visit(t,h)
            elif op=='or':
                for t in args:
                    self.work.charge('skip',1)
                    if self.val[t]!=self.val[i]:continue
                    if k<self.n[t]:return visit(t,k)
                    k-=self.n[t]
                raise AssertionError('missed')
            assert not k
        visit(self.root,k)
        return S
    def rank(self,S):
        assert all(self.net.scope[self.root]>>j&1 for j in S)
        ranks=[None,0]
        self.work.charge('rank_cost',self.net.arcs+len(self.net.nodes))
        for i,(op,args) in enumerate(self.net.nodes[2:],2):
            if not self.n[i]:ranks.append(None)
            elif op=='lit':
                j,b=args
                ranks.append(0 if (j in S)==b else None)
            elif op=='and':
                k=0
                for t in reversed(args):
                    if ranks[t] is None:
                        k=None
                        break
                    k=k*self.n[t]+ranks[t]
                ranks.append(k)
            else:
                k=None
                v=0
                for t in args:
                    if self.val[t]!=self.val[i]:continue
                    if ranks[t] is not None:
                        assert k is None
                        k=v+ranks[t]
                    v+=self.n[t]
                ranks.append(k)
        return ranks[self.root]

def lift(V,C,D,S,w):
    rows=C+[(t,) for j in sorted(S) for t in D[j]]+[tuple(-t for t in D[j]) for j in sorted(D.keys()-S)]
    def solve(rows):
        w.charge('backtrack',1,50000)
        simp=simplify_units(rows,w)
        if simp is None:return
        forced,rest=simp
        if not rest:return forced
        counts=Counter(t for row in rest for t in row)
        t=min(counts,key=lambda t:(-counts[t]-counts[-t],-counts[t],t))
        for v in (t,-t):
            u=solve(rest+[(v,)])
            if u is not None:return forced|u
    answer=solve(rows)
    assert answer is not None
    x={j:j in answer for j in V}
    def sign(t):return (abs(t)==TRUE or x[abs(t)])==(t>0)
    w.charge('checked',sum(map(len,rows)))
    assert all(any(sign(t) for t in c) for c in C)
    assert S=={j for j in D if all(sign(t) for t in D[j])}
    return x

def queries(D,L,N):
    rng=Random(614)
    yield 'all',{},[],[]
    yield 'size',dict.fromkeys(D,1),[],[]
    yield 'minimum',dict.fromkeys(D,-1),[],[]
    yield 'trade',{i:(3 if i in L-N else 1) for i in D},[],[]
    yield 'old',dict.fromkeys(D,1),L,[]
    yield 'new',dict.fromkeys(D,1),N,[]
    yield 'none',{},[],D
    yield 'pair',{},[18,511],[]
    yield 'five',{},[199,243,924,1286,1601],[]
    for k in range(4):yield 'signed'+str(k),{j:rng.randint(-10,10) for j in D},[],[]

def main():
    V,C,D,L,N=inputs()
    net,root=build(V,C,D,Work())
    net.unique.clear()
    w=Work()
    effort=Work()
    for tag,weights,on,off in queries(D,L,N):
        q=Query(net,root,w,weights,on,off)
        print('case',tag,q.best,q.total)
        if not q.total:continue
        for k in sorted({0,q.total//2,q.total-1}):
            S=q.select(k)
            assert q.rank(S)==k
            assert q.best==sum(weights.get(j,0) for j in S)
            assert set(on)<=S and S.isdisjoint(off)
            print('selected',tag,len(S),len(S&L),len(S&N),sha256(str(sorted(S)).encode()).hexdigest())
            lift(V,C,D,S,effort)
    print('work',dict(w),dict(effort))
if __name__=='__main__':main()
