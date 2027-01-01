from exposed643 import *
from products import bits
def allows(A,v):
    return all(c&~v for c in A)
def robust(W,A,B,w):
    Z=sum(b for b in W if b in B)
    core=[]
    for c in A:
        w.charge('subsets',len(B))
        if allows(B,c&~Z):
            assert c&Z
            core.append(c&Z)
    kept=[]
    for c in sorted(set(core),key=lambda u:(u.bit_count(),u)):
        w.charge('subset2',len(kept))
        if allows(kept,c):kept.append(c)
    return Z,kept
def best(W,Z,R,w):
    if not Z:return 0,1,0,1
    weights={b:W[b] for b in bits(Z)}
    O=tree_order(weights,R,w)
    f=Frontier(O,R,w)
    @cache
    def rec(u):
        w.charge("best",1,200000)
        if u==1:return 0,1,0
        i,l,h=f.dag.nodes[u]
        choices=[]
        if l:choices.append(rec(l))
        if h:
            d,n,v=rec(h)
            t=O[i-1]
            choices.append((d+W[t],n,v|t))
        d=max(a for a,b,c in choices)
        return d,sum(b for a,b,c in choices if a==d),min(c for a,b,c in choices if a==d)
    z=rec(f.root)
    rec.cache_clear()
    f.rank(z[-1])
    return *z,f.total
def trivial(W,A,B,w):
    n=0
    for b in W:
        if b not in B:continue
        for c in A:
            if c&b:
                w.charge("baseline",len(B))
                if allows(B,c^b):break
        else:n+=W[b]
    return n
def close(W,A,v,w):
    assert allows(A,v)
    for t in W:
        w.charge('close',len(A))
        if allows(A,v|t):v|=t
    return v
def run():
    for p,V,F,G,D in each():
        if p[0]!=16:continue
        w=Work()
        R,_,_=event(F,G,D,w)
        a=Projection(V,F,D)
        b=Projection(V,F+R,D)
        L,W,A,B=refine(a,b)
        Z,K=robust(W,A,B,w)
        d,n,v,total=best(W,Z,K,w)
        addable=trivial(W,A,B,w)
        decode=lambda m:{j for j in L if m&L[j]}
        assert d==len(decode(v))
        assert addable==sum(W[t] for t in bits(Z) if t not in K)
        print('out',p,len(W),len(A),len(B),Z.bit_count(),len(decode(Z)),addable,len(K),total,d,n,sorted(decode(v)))
        print('kern',p,Counter(c.bit_count() for c in K))
        for order0 in [list(W),list(reversed(W))]:
            s=close(order0,B,0,w)
            t=close(order0,A,s|v,w)
            x=b.witness(decode(s),w)
            y=a.witness(decode(t),w)
            assert valid(x,F+R) and valid(y,F) and labels(x,D)==decode(s) and labels(y,D)==decode(t)
            assert not decode(v)&decode(s) and decode(s)|decode(v)<=decode(t)
            print('probe',p,len(decode(s)),len(decode(t)),len(decode(t)-decode(s)))
        print('work',p,dict(w))
if __name__=='__main__':run()
