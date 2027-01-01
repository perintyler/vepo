from inspect597 import *
from conditional_prices import minimize
from caller_diagrams import facts,certify
from retention_proof import objective

def fresh():
    path=Path(__file__).parent.parent/'compose584/main.log'
    assert sha256(path.read_bytes()).hexdigest()=='ea13779500f8e51c7fee7b9abc689756d74d1d2362313045015527e3d615aa68'
    K,n,_,variables,C,_,H,R=json.loads(path.read_text().splitlines()[0][6:])
    D=sorted(j for j in H if R[0][j])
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
def residual(dag,R,P,rows,w,source):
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
            source[q].append((a,(tuple(sorted(set(c))),)))
            out[q]=dag.apply(out[q],a,True)
    return dict(out)
def resolvent(a,b,i):
    assert i in a and -i in b
    return tuple(sorted((set(a)-{i})|(set(b)-{-i})))

def eliminate(dag,M,source,w):
    M=dict(M)
    M.pop((),None)
    source.pop((),None)
    order=[]
    while True:
        at=defaultdict(list)
        for c in M:
            w.charge('pivot',len(c))
            for t in c:at[t].append(c)
        if not at:return order,M.get((),0)
        def degree(j):
            x,y=len(at[j]),len(at[-j])
            return x*y,x+y,j
        i=min(set(map(abs,at)),key=degree)
        order.append((i,[(c,M[c]) for c in at[i]]))
        for a in at[i]:
            for b in at[-i]:
                w.charge('resolution',1,100000)
                g=dag.apply(M[a],M[b])
                if not g:continue
                v=resolvent(a,b,i)
                if any(-t in v for t in v):continue
                M[v]=dag.apply(M.get(v,0),g,True)
                source[v].append((g,(i,a,b)))
        for c in at[i]+at[-i]:del M[c]
def complete(dag,order,R,A):
    neg=negate(dag)
    Y=defaultdict(int)
    for i,L in reversed(order):
        z=0
        for c,a in L:
            for t in c:
                if t!=i:a=dag.apply(a,neg(Y[t]) if t>0 else Y[-t])
            z=dag.apply(z,a,True)
        Y[i]=z
    X={i:dag.apply(R[i],dag.apply(neg(R[-i]),Y.get(i,0)),True) for i in A}
    neg.cache_clear()
    return X

def derive(dag,B,P,H,proof,origins,fail,rows,w):
    K={tuple(sorted(set(c))) for c in rows}
    neg=negate(dag)
    while fail:
        w.charge('deep',1,2000)
        x=witness(dag,fail,w)
        seen=set()
        must=set()
        payers=set()
        def rec(c):
            if c in seen:return
            origin=next(u for a,u in origins[c] if next(values(dag,[a],x)))
            if len(origin)==1:
                row=origin[0]
                assert row in K and set(c)<=set(row)
                diff=tuple(t for t in row if t not in c)
                J,L,S=trace(dag,B,proof,diff,x,w)
                known=set(L)|{-pay-j for j in J}
                for t,d in S:
                    assert d in K and t in d and all(-i in known for i in d if i!=t)
                    known.add(t)
                assert all(-t in known for t in diff)
                must.update(L)
                payers.update(J)
            else:
                i,a,b=origin
                assert c==resolvent(a,b,i)
                rec(a)
                rec(b)
            seen.add(c)
        rec(())
        assert payers
        g=1
        for t in sorted(must):g=dag.apply(g,B[t])
        J=tuple(sorted(payers))
        H[J]=dag.apply(H.get(J,0),g,True)
        v=g
        for j in J:v=dag.apply(v,neg(P.get(j,0)))
        assert next(values(dag,[v],x))
        fail=dag.apply(fail,neg(v))
        print('resolve',len(seen),J,sorted(must))
    neg.cache_clear()
from conditional_prices import components, simplify, inverter
from itertools import combinations
def prune(dag,rows,w):
    inv=inverter(dag)
    M={}
    for r in sorted(rows,key=lambda r:(len(r),r)):
        u=rows[r]
        if len(r)<10:
            L=(y for i in range(1,len(r)) for y in combinations(r,i))
        else:L=(t for t in M if set(t)<set(r))
        for j in L:
            w.charge('prune',1)
            if j in M:u=dag.apply(u,inv(M[j]))
        if u:M[r]=u
    inv.cache_clear()
    return M

def optimize(dag,guards,forced,W,w):
    R,paid=simplify(dag,prune(dag,guards,w),forced,W,w)
    R=prune(dag,R,w)
    parts=components(R)
    print('price',len(R),len(parts),sorted([(len(S),len(L),len(set(R[i] for i in L))) for S,L in parts],reverse=True)[:4])
    if any(len(S)>40 for S,L in parts):
        S,L=max(parts,key=lambda p:len(p[0]))
        for i,k in Counter(t for r in L for t in r).most_common():
            print('weight',i,k,float(W[i]/max(W)),sum(1 for r in L if i in r and R[r]==1))
        for r in sorted(L):print('row',r,R[r],dag.supports[R[r]].bit_count())
        raise SystemExit()
    for S,L in parts:
        cells=Work()
        @cache
        def rec(q):
            w.charge('local',1,150000)
            cells.charge('rows',len(q)+1,400000)
            w['peak']=max(w['peak'],cells['rows'])
            if not q:return ()
            k=min(dag.nodes[u][0] for i,u in q)
            if k>dag.n:
                w.charge('leaf',1)
                return tuple((j,1) for j in hit([L[i] for i,u in q],W,w)[2])
            w.charge('partition',len(q)**2)
            J={L[i]:(i,u) for i,u in q}
            P=components(J)
            if len(P)>1:
                G=[]
                for _,F in P:G.extend(rec(tuple(sorted(J[r] for r in F))))
                return tuple(sorted(G))
            def step(t):
                out=[]
                for i,u in q:
                    e=dag.nodes[u]
                    v=e[t] if e[0]==k else u
                    if v:out.append((i,v))
                return dict(rec(tuple(out)))
            a,b=step(1),step(2)
            ans=tuple((j,dag.make(k,a.get(j,0),b.get(j,0))) for j in sorted(a.keys()|b.keys()))
            cells.charge('rows',len(ans),400000)
            return ans
        for j,u in rec(tuple((i,R[r]) for i,r in enumerate(L))):
            paid[j]=dag.apply(paid.get(j,0),u,True)
        rec.cache_clear()
    return paid

def loop():
    K,n,D,C,A,b,T,W,rows,units,dag,B=fresh()
    H={}
    w=Work()
    try:
        for i in range(35):
            print('round',i,len(H))
            dag,Y=compact(dag,B|H)
            B={k:Y[k] for k in B}
            H={k:Y[k] for k in H}
            F={t-pay:u for t,u in B.items() if pay<=t<TRUE}
            P=optimize(dag,H,F,W,w)
            proof=defaultdict(list)
            R=reach(dag,B,P,T,rows,w,proof)
            source=defaultdict(list)
            M=residual(dag,R,P,rows,w,source)
            bad=[]
            for k,c in enumerate(rows):
                z=1
                for t in c:z=dag.apply(z,R[-t])
                if z:bad.append((k,z))
            assert bool(bad)==bool(M.get(()))
            order,fail=eliminate(dag,M,source,w)
            print('project',len(M),len(order),len(bad),bool(fail),len(dag.nodes),len(dag.ops))
            if not bad and not fail:
                X=complete(dag,order,R,A)
                certify(dag,X,P,C,units,T,F,H,w)
                print('solved',i+1,len(H),len(compact(dag,X|{pay+i:u for i,u in P.items()})[0].nodes))
                return D,dag,X,b,P,W,H
            if bad:strengthen(dag,B,P,proof,bad,rows,H,w,T)
            if fail:derive(dag,B,P,H,proof,source,fail,rows,w)
        raise OverflowError('round cap')
    finally:print('work',len(dag.nodes),len(dag.ops),dict(w))
if __name__=='__main__':loop()
