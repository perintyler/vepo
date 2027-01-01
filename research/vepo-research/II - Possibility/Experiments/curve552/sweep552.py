from bias551 import *
from bisect import bisect_right

def envelope(lines):
    # Each line has intercept, slope and a mismatch mask.
    best={}
    for a,b,z in lines:
        if b not in best or (a,z)<best[b]:best[b]=(a,z)
    starts=[]
    pieces=[]
    for b in sorted(best,reverse=True):
        a,z=best[b]
        while pieces:
            c,d,y=pieces[-1]
            t=Fraction(a-c,d-b)
            if t>starts[-1]:break
            starts.pop()
            pieces.pop()
        starts.append(t if pieces else Fraction(0))
        pieces.append((a,b,z))
    return starts,pieces

def block(V,Q,cost,w):
    ids=sorted(V)
    w['max']=max(w['max'],len(V))
    if len(V)>16:raise OverflowError('scope')
    w.charge('local',1<<len(V),400000)
    w.charge('conditions',(1<<len(V))*(len(V)+len(Q)))
    lines=[]
    for bits in range(1<<len(V)):
        z=sum(1<<i for k,i in enumerate(ids) if bits>>k&1)
        if any(z&s==m for s,m in Q):continue
        a=b=0
        for i in ids:
            if z>>i&1:
                u,v=cost[i]
                a+=u
                b+=v
        lines.append((a,b,z))
    return envelope(lines)

def validate(C,F,target,z,w):
    T=[soft(r,g,target[j]^bool(z>>j&1)) for j,(_,_,r,g,b,v) in enumerate(F)]
    E=conflict(C,T,range(len(T)),w)
    if E is not None:
        assert E
        # Recheck the conflict with all other preferences absent.
        assert simplify_units(C+[c for j in sorted(E) for c in T[j]],w) is None
        return E
    fixed,R=simplify_units(C+[c for t in T for c in t],w)
    x={abs(i):i>0 for i in fixed}
    if R:raise OverflowError('residual')
    return x

def sweep(cost,oracle,w):
    blocks={}
    owner={}
    for i,(a,b) in enumerate(cost):
        blocks[i]=({i},[],envelope([(0,0,0),(a,b,1<<i)]))
        owner[i]=i
    t=Fraction(0)
    curve=[]
    conflicts=[]
    for iteration in range(10000):
        nxt=None
        A=B=Z=0
        for V,Q,(starts,lines) in blocks.values():
            w.charge('parts',1)
            k=bisect_right(starts,t)-1
            a,b,z=lines[k]
            A+=a
            B+=b
            Z|=z
            if k+1<len(starts) and (nxt is None or starts[k+1]<nxt):nxt=starts[k+1]
        x=oracle(Z)
        if isinstance(x,dict):
            if curve:
                u,c,d,y=curve[-1]
                assert t>u and A+B*t==c+d*t and B<d
            w.charge('accepted',1,4096)
            curve.append((t,A,B,Z))
            if nxt is None:
                assert B==Z==0
                return curve,conflicts
            t=nxt
        else:
            w.charge('learned',1,4096)
            mask=sum(1<<i for i in x)
            forbid=Z&mask
            assert forbid
            conflicts.append((mask,forbid))
            V=set()
            Q=[(mask,forbid)]
            for k in sorted({owner[i] for i in x}):
                vs,qs,_=blocks.pop(k)
                V.update(vs)
                Q.extend(qs)
            key=min(V)
            for i in V:owner[i]=key
            if len(V)>16:print('large',len(V),len(Q),sorted(V)[:30])
            blocks[key]=(V,Q,block(V,Q,cost,w))
    raise OverflowError('rounds')

def real(a,F,C,d,x):
    N=a.total
    target=[presence(d,r,g) for _,_,r,g,b,v in F]
    cost=[(b*(2*v-N if h else N-2*v),b) for (*_,b,v),h in zip(F,target)]
    w=Work()
    base=objective(F,N,d)
    assert all(satisfies(c,d) for c in C)
    def oracle(z):
        y=validate(C,F,target,z,w)
        if isinstance(y,dict):
            assert y.keys()==x.keys() and all(satisfies(c,y) for c in C)
            assert z==sum(1<<j for j,(_,_,r,g,b,v) in enumerate(F) if target[j]!=presence(y,r,g))
        return y
    try:
        curve,Q=sweep(cost,oracle,w)
        assert curve[0][1]+base==objective(F,N,x)
        assert dist(F,x,d)==curve[0][2]
        print('summary',len(curve),len(Q),float(curve[1][0]/N),float(curve[-1][0]/N))
        reversals=[i for i in range(1,len(curve)) if curve[i][3]&~curve[i-1][3]]
        print('reversals',len(reversals),reversals[:10])
        print('json',json.dumps([[(str(t/N),a+base,b,z) for t,a,b,z in curve],Q]))
    finally:print('work',dict(w))
if __name__=='__main__':
    a,F,C,D,X=begin()
    real(a,F,C,D[1],X[1])
