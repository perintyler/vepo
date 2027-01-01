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
    @cache
    def exchange(L,J):
        w.charge('exchange',1,600)
        r=simplify_units(rows+[(t,) for t in L]+[(-pay-i,) for i in J],w)
        if r is None:
            assert J
            return [J]
        return [tuple(sorted((*J,t-pay))) for t in sorted(r[0]) if pay<=t<TRUE]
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
            if len(bad)<=2 and 1<len(J)<=4:
                implied={r[0] for r in exchange(L,())}
                for j in J:
                    for r in exchange(L,tuple(i for i in J if i!=j)):
                        if not implied.isdisjoint(r):continue
                        w.charge('substitutions',1,100000)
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
from conditional_prices import components,simplify,local,inverter
def cheaper(dag,terms,w):
    L=sorted(((u,a) for u,a in terms.items() if u>=2 and a),key=lambda z:(-abs(z[1]),z[0]))
    inv=inverter(dag)
    def rec(context,c,L):
        w.charge('compare',1,200000)
        free=[]
        w.charge('terms',len(L))
        for u,a in L:
            if not dag.apply(context,u):continue
            if not dag.apply(context,inv(u)):c+=a
            else:free.append((u,a))
        if c+sum(max(a,0) for u,a in free)<0:return context
        if c+sum(min(a,0) for u,a in free)>=0:return 0
        u,a=free[0]
        left=rec(dag.apply(context,inv(u)),c,free[1:])
        right=rec(dag.apply(context,u),c+a,free[1:])
        return dag.apply(left,right,True)
    z=rec(1,terms[1],L)
    inv.cache_clear()
    return z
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

def optimize(dag,H,F,W,w):
    R,P=simplify(dag,prune(dag,H,w),F,W,w)
    for S,L in components(R):
        if len(S)<32 or len({R[r] for r in L})<8:
            opt=local(dag,R,(S,L),W,w)
        else:
            w.charge('pivots',1,200)
            cnt=Counter(i for r in L for i in r)
            j=min(S,key=lambda j:(-cnt[j],j))
            yes={r:R[r] for r in L if j not in r}
            no=defaultdict(int)
            for r in L:
                rest=tuple(i for i in r if i!=j)
                assert rest
                no[rest]=dag.apply(no[rest],R[r],True)
            A=optimize(dag,yes,{},W,w)
            A[j]=1
            B=optimize(dag,no,{},W,w)
            q=Counter()
            for k in S:
                q[A.get(k,0)]+=W[k]
                q[B.get(k,0)]-=W[k]
            a=cheaper(dag,q,w)
            inv=inverter(dag)
            b=inv(a)
            inv.cache_clear()
            print('pivot',j,len(S),len(L),len(q),a,dag.supports[a].bit_count())
            opt={k:dag.apply(dag.apply(a,A.get(k,0)),dag.apply(b,B.get(k,0)),True) for k in S}
        for i,u in opt.items():P[i]=dag.apply(P.get(i,0),u,True)
    return P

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
def compare(result):
    D,dag,X,b,P,W,H=result
    from cost600 import read
    from verify598 import zero
    p,ids,old,z,Q,ix=read()
    assert ids==D
    Y=[0,1]
    for i,l,h in old.nodes[2:]:Y.append(dag.make(i,Y[l],Y[h]))
    U=Counter({1:b-z})
    for j,u in P.items():U[u]+=W[j]
    for u,a in Q.items():U[Y[u]]-=a
    w=Work()
    assert zero(dag,U,w)
    print('complete match',len(U),dict(w))
if __name__=='__main__':compare(loop())
