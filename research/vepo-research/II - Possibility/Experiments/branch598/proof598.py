from audit597 import *
from small598 import charge
from itertools import product
def active(dag,F,x):
    return {t for t,v in zip(F,values(dag,F.values(),x)) if v}
def proof(rows,units,w):
    seen={t:None for t in units}
    for i in units:
        if -i in seen:return {i,-i},[]
    pending=rows
    while True:
        new=False
        todo=[]
        for c in pending:
            w.charge('discover',len(c))
            if any(t in seen for t in c):continue
            unknown=[t for t in c if -t not in seen]
            if not unknown:
                used=[c]
                leaves=set()
                visited=set()
                def trace(t):
                    if t in visited:return
                    visited.add(t)
                    R=seen[t]
                    if R is None:
                        leaves.add(t)
                    else:
                        used.append(R)
                        for i in R:
                            if i!=t:trace(-i)
                for t in c:trace(-t)
                return leaves,used
            if len(unknown)==1:
                seen[unknown[0]]=c
                new=True
            else:todo.append(c)
        if not new:return None
        pending=todo

def splits(V):
    return list(product(*[(v,-v) for v in V]))
def checked(C,T,L,J,V,w):
    R=C+[(i,) for i in L]+[r for j in J for r in T[j]]
    return all(simplify_units(R+[(i,) for i in side],w) is None for side in splits(V))
def cut(rows,C,T,signs,paid,w):
    units=signs|{-pay-i for i in range(len(T)) if i not in paid}
    for V in [(),(1627,),(1627,1628)]:
        reasons=[proof(rows,units|set(side),w) for side in splits(V)]
        if all(reasons):break
    else:raise ValueError('attainment open')
    leaves=set().union(*(L-set(side) for (L,_),side in zip(reasons,splits(V))))
    L=sorted(t for t in leaves if t>-pay)
    J=sorted(-pay-t for t in leaves if t<=-pay)
    assert set(L)<=signs and J and not paid.intersection(J)
    assert checked(C,T,L,J,V,w)
    used=defaultdict(set)
    for _,subset in reasons:
        for r in subset:
            for t in r:
                if pay<=t<TRUE:used[t-pay].add(frozenset(r)-{t})
    alternatives=[]
    for j in J:
        assert used[j]
        w.charge('replacements',len(T))
        alternatives.append([i for i,g in enumerate(T) if used[j]<={frozenset(c) for c in g}])
    return V,L,J,alternatives

def add(dag,B,P,H,gaps,D,rows,C,T,w):
    neg=negate(dag)
    for k,u in gaps:
        while u:
            w.charge('counterexamples',1,1000)
            x=witness(dag,u,w)
            signs={t for t in active(dag,B,x) if abs(t)<pay or t==TRUE}
            paid=active(dag,P,x)
            V,L,J,alternatives=cut(rows,C,T,signs,paid,w)
            print('cut',k,[D[i] for i in bits(x)],V,L,J,list(map(len,alternatives)))
            z=1
            for t in L:z=dag.apply(z,B[t])
            for S in product(*alternatives):
                w.charge('batch',1,5000)
                r=tuple(sorted(set(S)))
                assert checked(C,T,L,r,V,w)
                print("proof",json.dumps([L,r,V]))
                H[r]=dag.apply(H.get(r,0),z,True)
            v=z
            for j in J:v=dag.apply(v,neg(P.get(j,0)))
            assert next(values(dag,[v],x)) and tuple(J) in H
            u=dag.apply(u,neg(v))
    neg.cache_clear()

def loop():
    p,D,A,rows,dag,B,T,W,b,F,H=instance()
    C=cached()[2]
    preload(dag,B,H,rows)
    w=Work()
    try:
        for i in range(24):
            print('iteration',i,len(H))
            dag,Y=compact(dag,B|H)
            B={k:Y[k] for k in B}
            H={k:Y[k] for k in H}
            F={t-pay:u for t,u in B.items() if pay<=t<TRUE}
            P=charge(dag,F,H,W,w)
            R=reach(dag,B,P,T,rows,w,defaultdict(list))
            X,bad,gaps=test(dag,R,P,A,rows,w,D)
            print('probe',len(dag.nodes),len(dag.ops))
            if not gaps:return p,D,A,rows,dag,B,T,W,b,F,H,P,X
            add(dag,B,P,H,gaps,D,rows,C,T,w)
        raise ValueError('round limit')
    finally:print('work',len(dag.nodes),len(dag.ops),dict(w))
if __name__=='__main__':
    args=loop()
    p,D,A,rows,dag,B,T,W,b,F,H,P,X=args
    compacted,Z=compact(dag,X|{pay+i:u for i,u in P.items()})
    print('model',json.dumps([D,compacted.nodes,sorted(Z.items())],separators=(',',':')))
