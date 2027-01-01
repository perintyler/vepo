from itertools import product
from collections import Counter
from random import Random
from history import prefixes
from row_hint import _dist,certify,Answer

def construct(X,Y,d,flip):
    n=len(X)
    assert len(Y)==n>=2 and d>=1
    H=1+n.bit_length()
    D=max(1,(d-1).bit_length())
    K=(n-1).bit_length()
    L=H+3*(H+D+2)
    g={}
    def fresh():
        v=len(g)
        g[v]=()
        return v
    def step(v):
        p=fresh()
        assert len(g[v])<2
        g[v]+=(p,)
        return p
    def line(v,h):
        for _ in range(h):
            v=step(v)
        return v
    def distribute(v,S,h):
        if not S:
            return
        assert 1<=h and len(S)<=2**h and not g[v]
        # Put slack immediately below the root.
        k=max(1,(len(S)-1).bit_length())
        v=line(v,h-k)
        if k==1:
            g[v]=tuple(S)
            return
        middle=len(S)//2
        for part in [S[:middle],S[middle:]]:
            distribute(step(v),part,k-1)
    a,b=fresh(),fresh()
    w=fresh()
    P=[fresh() for _ in Y]
    Xs=[fresh() for _ in X]
    def side(A):
        dummy=fresh()
        q=step(dummy)
        hub=step(q)
        if A:
            step(q) # Any terminal row disables the shared-exit shortcut.
        distribute(hub,P,L-H-2)
        r=fresh()
        t=step(r)
        g[t]=(hub,)
        if A:
            u=step(t)
            g[line(u,L-H-3)]=(w,)
        else:
            u=None
            g[t]+=(w,)
        return dummy,r,u
    da,ra,pad=side(True)
    db,rb,_=side(False)
    g[line(a,H-1)]=(da,ra)
    pairs=[]
    for x in Xs+[rb]:
        v=fresh()
        g[v]=(x,db)
        pairs.append(v)
    distribute(b,pairs,H-1)
    for x in Xs:
        step(x)
    features={j:fresh() for j in range(d) if any(z>>j&1 for z in X)}
    for i,x in enumerate(Xs):
        distribute(g[x][0],[v for j,v in features.items() if X[i]>>j&1],D)
    for j,v in features.items():
        distribute(v,[p for p,z in zip(P,Y) if z>>j&1],L-H-1-D)
    count=len(g)-len(P)
    target=1<<(count-1).bit_length()
    extra=[fresh() for _ in range(target-count)]
    if extra:
        assert H+2+len(extra).bit_length()<L
        g[pad]+=(extra[0],)
        for j,u in enumerate(extra):
            g[u]=tuple(extra[2*j+1:2*j+3])
    f=lambda x:-x if flip else x
    return ({f(v):tuple(map(f,ps)) for v,ps in g.items()},(f(a),f(b)),f(w),
            list(map(f,Xs)),list(map(f,P)),H,L,target)

def check(X,Y,d,flip,c):
    g,I,w,Xs,P,H,L,r=construct(X,Y,d,flip)
    c['cases']+=1
    c['vertices']+=len(g)
    assert c['cases']<=800 and c['vertices']<=2_000_000
    assert max(map(len,g.values()))==2 and len(g)==r+len(P)
    a,b=(_dist(g,i) for i in I)
    assert a.keys()&b.keys()==set(P)|{w} and a.keys()|b.keys()==set(g)
    assert a[w]==L and b[w]==H+2
    assert all(a[p]==b[p]==L for p in P)
    assert {v for v in g if min(a.get(v,L),b.get(v,L))>=L}==set(P)
    assert all(b[x]==H for x in Xs)
    expected=Answer(I,w,w)
    assert certify(g,I,(1,1))==expected
    obs={v:g[v] for v in g if v not in P}
    assert any(k==r and f==set(P) and h==g for k,h,f in prefixes(g,I))
    bad=False
    for x,z in zip(Xs,X):
        reach=_dist(g,x)
        for p,y in zip(P,Y):
            c['pairs']+=1
            assert (p in reach)==bool(z&y)
            if not z&y:
                bad=True
                test=g|{p:(x,)}
                assert certify(test,I,(1,1))==Answer(I,x,x)
                c['attacks']+=1
    if not bad:
        for start in [a,b]:
            for v,h in start.items():
                if h<=H+1:
                    assert set(P)<=_dist(g,v).keys()
    assert certify(obs,I,(1,1))==(None if bad else expected)
    c['unstable' if bad else 'stable']+=1
    c['max_rows']=max(c['max_rows'],r)

if __name__=='__main__':
    c=Counter()
    for a,b,e,f in product(range(4),repeat=4):
        for flip in [False,True]:
            check([a,b],[e,f],2,flip,c)
    print('exhaustive',c,flush=True)
    rng=Random(9821)
    for n in [3,4,7,8,15,16,31]:
        d=n.bit_length()+2
        for flip in [False,True]:
            for X,Y in [([1]*n,[1]*n),([1]+[3]*(n-1),[2]+[3]*(n-1)),
                        ([rng.randrange(1<<d) for _ in range(n)],[rng.randrange(1<<d) for _ in range(n)])]:
                check(X,Y,d,flip,c)
    print('total',c)
