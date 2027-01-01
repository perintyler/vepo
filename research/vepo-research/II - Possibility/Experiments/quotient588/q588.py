from trans587 import *
from final577 import factors
def coverage(T):
    h=len(T)-1
    return factors({i:(T[h][0]-T[h^i][0],0) for i in T})
def lift(p,D,J,S,P,trans):
    T,W,b=price(p)
    tags={j:0 for j in J}
    A=Counter()
    for H,tab in clean():
        for i,j in enumerate(H):
            tags[j]=sum(1<<k for t,k in enumerate(H) if tab[1<<i][0]==tab[1<<i|1<<t][0])
        classes={}
        c=coverage(tab)
        for s,(v,m) in tab.items():
            u=join(tags[H[i]] for i in bits(s))
            assert classes.setdefault(u,v)==v
            assert sum(d for k,d in c.items() if s&k)==v
        assert len(classes)==len(set(classes.values()))
        assert all(v<t for x,v in classes.items() for y,t in classes.items() if x!=y and x&y==x)
        for s,d in c.items():
            g=frozenset(H[i] for i in bits(s))
            A[g|{j for j in S if trans[j]&g}]+=d
    B=tags|{j:(P[j]<<3000)|join(tags[k] for k in trans[j]) for j in S}
    assert max(J)<3000
    for i in bits(join(P[j] for j in S)):
        A[frozenset(j for j in S if P[j]>>i&1)]+=W[i]
    return B,{g:v for g,v in A.items() if v}
def domain():
    p,C,J,ix,D,prior,trans,changes,L,P,M=scan()
    S={D[i] for i in bits(greedy(L,(1<<len(D))-1,range(len(D)),Work()))}
    assert len(S)==366 and not fails(L,sum(1<<D.index(j) for j in S),Work())
    B,A=lift(p,D,J,S,P,trans)
    return p,C,J,ix,S,trans,P,M,B,A
def main():
    p,C,J,ix,S,trans,P,M,B,A=domain()
    print('spectrum',len(A),Counter(map(len,A)),sum(v<0 for v in A.values()))
    for g,v in A.items():
        if v<0:print('negative',sorted(g),v/p.a.total)
    w=Work()
    a=Image(B,w)
    print('size',a.size,log2(a.size),len(a.tables),len(a.free),len(a.part),sum(len(t) for h,t,c in a.tables),sorted(a.stats.items()))
    print('work',dict(w))
    r=Random(588)
    for i in range(240):
        if i<120:
            k=[0,a.size-1,r.randrange(a.size)][min(2,i)]
            D=a.select(k)
        else:
            D={j for j in B if r.randrange(2)}
            k=a.rank(D)[0]
        E=a.select(k)
        assert a.rank(E)[0]==k and D<=E
        pred=ix.loss+sum(v for g,v in A.items() if g&D)
        assert pred==ix.loss+sum(v for g,v in A.items() if g&E)
        U=S&E
        Y=E.intersection(J).union(*(trans[j] for j in U))
        _,x=ix.model(Y)
        y=assignment(x,join(M[j] for j in U))
        w.charge('check',len(C)+len(p.chunks))
        assert all(satisfies(c,y) for c in C) and cost(p,y)==pred
        live=labels(p.chunks,y)
        assert all(live[j] for j in E)
    print('checked',dict(w))
if __name__=='__main__':main()
