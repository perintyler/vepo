from inspect597 import *
from conditional_prices import minimize
from caller_diagrams import facts,certify
from retention_proof import objective

def fresh():
    path=Path(__file__).parent.parent/'compose584/main.log'
    assert sha256(path.read_bytes()).hexdigest()=='ea13779500f8e51c7fee7b9abc689756d74d1d2362313045015527e3d615aa68'
    K,n,_,variables,C,_,H,R=json.loads(path.read_text().splitlines()[0][6:])
    D=sorted(j for j in H if R[1][j])
    C=list(map(tuple,C))
    A={i:False for i in variables}
    b,T,W=objective(K,n)
    rows=C+[tuple(c)+(pay+i,) for i,t in enumerate(T) for c in t]
    units=[K[j][2:4] for j in D]
    w=Work()
    dag,B=facts(rows,units,w)
    print('init',len(D),len(K),len(C),len(A),len(T),dict(w))
    return K,n,D,C,A,b,T,W,rows,units,dag,B
def strengthen(dag,B,P,proof,bad,rows,H,w,T):
    K={tuple(sorted(set(r))) for r in rows}
    neg=negate(dag)
    new=Counter()
    from itertools import product
    from math import prod
    ids=defaultdict(set)
    for i,group in enumerate(T):
        for r in group:ids[frozenset(r)].add(i)
    for k,u in bad:
        c=tuple(sorted(set(rows[k])))
        while u:
            w.charge('cuts',1,10000)
            x=witness(dag,u,w)
            J,L,steps=trace(dag,B,proof,c,x,w)
            w.charge('proof',len(steps)+1)
            replay(K,c,J,L,steps)
            g=1
            for i in L:g=dag.apply(g,B[i])
            v=g
            for j in J:v=dag.apply(v,neg(P.get(j,0)))
            assert next(values(dag,[v],x))
            alt={j:[] for j in J}
            for r in [c]+[d for t,d in steps]:
                for t in r:
                    if pay<=t<TRUE:alt[t-pay].append(ids[frozenset(r)-{t}])
            sets=[sorted(set.intersection(*L)) for L in alt.values()]
            if len(bad)>30 and len(J)>2 or prod(map(len,sets))>256:sets=[[j] for j in J]
            for S in product(*sets):
                w.charge('replace',1,10000)
                r=tuple(sorted(set(S)))
                H[r]=dag.apply(H.get(r,0),g,True)
            assert J in H
            if len(bad)<5:print('cut',k,J,L)
            new[len(J)]+=1
            u=dag.apply(u,neg(v))
    neg.cache_clear()
    print('strengthen',len(H),sorted(new.items()),len(dag.nodes),len(dag.ops))
def residual(dag,R,P,rows,w):
    neg=negate(dag)
    out=defaultdict(int)
    for c in rows:
        u=1
        for t in c:
            u=dag.apply(u,neg(P.get(t-pay,0) if pay<=t<TRUE else R[t]))
        if not u:continue
        split=[(u,())]
        for t in c:
            if abs(t)>=pay:continue
            D=[]
            for a,r in split:
                w.charge('split',1,100000)
                y=dag.apply(a,R[-t])
                z=dag.apply(a,neg(R[-t]))
                if y:D.append((y,r))
                if z:D.append((z,r+(t,)))
            split=D
        for a,r in split:
            q=tuple(sorted(set(r)))
            out[q]=dag.apply(out[q],a,True)
    return dict(out)
def loop():
    K,n,D,C,A,b,T,W,rows,units,dag,B=fresh()
    H={}
    w=Work()
    try:
        for i in range(20):
            print('round',i,len(H))
            dag,Y=compact(dag,B|H)
            B={k:Y[k] for k in B}
            H={k:Y[k] for k in H}
            F={t-pay:u for t,u in B.items() if pay<=t<TRUE}
            P=minimize(dag,H,F,W,w)
            proof=defaultdict(list)
            R=reach(dag,B,P,T,rows,w,proof)
            X,bad,gaps=test(dag,R,P,A,rows,w,D)
            print('probe',len(dag.nodes),len(dag.ops))
            if not bad or i==19:
                M=residual(dag,R,P,rows,w)
                print('residual',len(M),len(set(M.values())),len(set(abs(t) for r in M for t in r)),Counter(map(len,M)))
                print('sample',list(M)[:12])
                if not gaps:
                    certify(dag,X,P,C,units,T,F,H,w)
                from cost600 import read
                p,domain,old,z,Q,ix=read()
                assert domain==D
                rng=Random(608)
                codes=[(1<<i) for i in range(len(D))]+[0,(1<<len(D))-1]+[rng.getrandbits(len(D)) for _ in range(100)]
                def total(d,Z,x):
                    val=[0,1]
                    for t,l,h in d.nodes[2:]:val.append(val[h] if x>>(t-1)&1 else val[l])
                    return val
                counts=Counter()
                for x in codes:
                    a=total(dag,P,x)
                    u=total(old,Q,x)
                    w.charge('compare',len(a)+len(u))
                    diff=z+sum(k*u[j] for j,k in Q.items())-b-sum(W[i]*a[j] for i,j in P.items())
                    assert diff>=0
                    counts[diff==0]+=1
                print('prices',counts)
                return dag,X,P,gaps
            strengthen(dag,B,P,proof,bad,rows,H,w,T)
    finally:print('work',len(dag.nodes),len(dag.ops),dict(w))
if __name__=='__main__':loop()
