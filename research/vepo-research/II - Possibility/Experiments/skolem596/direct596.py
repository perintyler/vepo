from probe596 import *
def evalset(dag,H,s):
    return {k for k,v in zip(H,values(dag,H.values(),s)) if v}
def main():
    p,D,A,rows,dag,B,T,W,b,F,H,P=lower()
    dag.ops.clear()
    w=Work()
    R=reach(dag,B,P,T,rows,w)
    X,bad,gaps=test(dag,R,P,A,rows,w,D)
    rng=Random(596)
    tests=[0,(1<<len(D))-1]+[1<<i for i in range(len(D))]+[rng.getrandbits(len(D)) for _ in range(24)]
    stats=Counter()
    w=Work()
    C=cached()[2]
    for s in tests:
        y=evalset(dag,P,s)
        G=evalset(dag,F,s)
        Q=sorted(r for r in evalset(dag,H,s) if G.isdisjoint(r))
        v,c,h=hit(Q,W,w)
        assert G<=y and all(y.intersection(r) for r in Q) and sum(W[i] for i in y-G)==v
        U=[(t,) for i in bits(s) for t in p.chunks[D[i]][2:4]]
        z=evalset(dag,X,s)|{i+pay for i in y}
        w.charge('check',len(rows)+len(U))
        assert all(any((abs(t) in z)==(t>0) for t in r) for r in rows+U)==(not any(values(dag,[g for _,g in gaps],s)))
        if not any(values(dag,[g for _,g in bad],s)):
            stats[s.bit_count()==1,'no refutation',c]+=1
            continue
        assert simplify_units(C+U+[r for i,t in enumerate(T) if i not in y for r in t],w) is None
        if c==1:stats[s.bit_count()==1,'strict',c]+=1
        elif c==2:
            assert len(y&{358,359})==1
            other=y^{358,359}
            assert G<=other and all(other.intersection(r) for r in Q) and sum(W[i] for i in other-G)==v
            strict=simplify_units(C+U+[r for i,t in enumerate(T) if i not in other for r in t],w) is None
            stats[s.bit_count()==1,'strict' if strict else 'open',c]+=1
        else:raise ValueError(c)
    print('checks',len(tests),stats,dict(w))
if __name__=='__main__':main()
