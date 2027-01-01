from leave375 import *
from detour import valid
from ordinal_diagram import Diagram,ZERO,ONE,scale
class BDD(Diagram):
    def conj(self,a,b):return self.apply(True,a,b)
    def inv(self,a):return self.apply(False,ONE,scale(-1,a))
    def join(self,a,b):return self.inv(self.conj(self.inv(a),self.inv(b)))
    def project(self,a,U):
        m={}
        def visit(z):
            k,i=z
            if not i:return z
            if i not in m:
                self.w.charge("forget",1)
                v,lo,hi=self.nodes[i]
                x,y=visit(lo),visit(hi)
                m[i]=self.join(x,y)if v in U else self.mk(v,x,y)
            return scale(k,m[i])
        return visit(a)
    def accept(self,z,S):
        n,i=z
        while i:
            v,a,b=self.nodes[i]
            k,i=b if v in S else a
            n*=k
        assert n in [0,1]
        return bool(n)
    def size(self,z,U):
        rank={v:i for i,v in enumerate(sorted(U))}
        memo={}
        def count(z,j):
            k,i=z
            if not i:return k<<(len(U)-j)
            v,a,b=self.nodes[i];r=rank[v]
            assert j<=r
            if i not in memo:memo[i]=count(a,r+1)+count(b,r+1)
            return (k*memo[i])<<(r-j)
        return count(z,0)
def symbolic(L,Q,seeds,groups,w):
    f=BDD(w);valids=ONE
    for c in Q:
        z=ZERO
        for x in sorted(c,key=abs,reverse=True):
            z=f.mk(abs(x),z,ONE)if x>0 else f.mk(-x,ONE,z)
        valids=f.conj(valids,z)
    out={};sizes=[]
    for j,S in enumerate(seeds):
        assert f.accept(valids,S)
        if j in out:continue
        z=ONE
        for v in sorted(L,reverse=True):
            z=f.mk(v,ZERO,z)if v in S else f.mk(v,z,ZERO)
        while True:
            old=z
            w.charge('rounds',1,1000)
            for g in groups:z=f.join(z,f.project(old,g))
            z=f.conj(z,valids)
            if old==z:break
        sizes.append(f.size(z,L))
        for i,T in enumerate(seeds):
            if f.accept(z,T):
                assert i not in out
                out[i]=j
    print('sizes',f.size(valids,L),sizes,w)
    return out,f.size(valids,L)
def brute(L,Q,seeds,groups,w):
    parent={};ix={}
    def root(x):
        while x!=parent[x]:
            parent[x]=parent[parent[x]];x=parent[x]
        return x
    order=sorted(L,key=lambda v:-sum(v in c or -v in c for c in Q))
    def visit(j,S):
        w.charge('search',1)
        if j==len(L):
            yield frozenset(S);return
        v=order[j]
        for b in (False,True):
            A=S|{v}if b else S
            done=set(order[:j+1])
            for c in checks[v]:
                w.charge('scan',len(c))
                if not any((abs(x)in A)==(x>0)for x in c):break
            else:yield from visit(j+1,A)
    checks=defaultdict(list)
    for c in Q:checks[max(map(abs,c),key=order.index)].append(c)
    for S in visit(0,set()):
        w.charge("models",1,200000)
        k=sum(1<<order.index(v)for v in S)
        parent[k]=k
        for j,g in enumerate(groups):
            sig=j,sum(1<<order.index(v)for v in S-g)
            z=ix.setdefault(sig,k)
            parent[root(z)]=root(k)
        if len(ix)>600000:raise OverflowError('index')
    first={}
    return {i:first.setdefault(root(sum(1<<order.index(v)for v in S)),i)for i,S in enumerate(seeds)}
def oldseeds(C,old,R,L):
    w=Work();U,Q,T=eliminate(L,R,1,(1,-1),w)
    assert replay(L,R,1,T,w)==(set(ids),[])
    A=set().union(*(g for s,g in T if s==1))
    for m in range(16):
        Y=A|{v for j,v in enumerate(ids)if m>>j&1}
        X={i for i in old if old[i]in Y}
        assert valid(X,C)
        yield X
def run():
    V,C,old,r,l=data();M=control()
    for c in [(-2127,2132),(-900,901)]:
        rep,R=quotient(set(old),[t for t in C if c!=t],Work())
        L=defaultdict(set)
        for i,v in rep.items():L[v].add(V[i-1])
        U,Q,T=eliminate(L,R,1,(1,-1),Work())
        assert replay(L,R,1,T,Work())==(U,Q)
        labels={v:L[v]for v in U};g=defaultdict(set)
        for v in U:
            if len(L[v])==1:g[next(iter(L[v]))].add(v)
        groups=list(g.values())
        seeds=[X&U for X in oldseeds(C,old,r,l)]
        print("case",c,len(U),len(Q))
        out,n=symbolic(labels,Q,seeds,groups,Work())
        print("merge",[out[j]for j in range(16)])
        bins=Counter()
        for i,j in out.items():bins[j]+=M[i]
        print("fraction",1-sum(m*m for m in bins.values())/sum(M.values())**2,flush=True)
        if n<=200000:
            w=Work()
            try:assert brute(labels,Q,seeds,groups,w)==out and w['models']==n
            except OverflowError as e:print("skip",str(e),w)
            else:print('match',w)
if __name__=='__main__':run()
