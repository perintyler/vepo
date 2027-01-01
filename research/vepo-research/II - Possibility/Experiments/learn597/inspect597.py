from index597 import *
def reach(dag,B,P,T,rows,w,proof):
    neg=negate(dag)
    R=defaultdict(int,{t:u for t,u in B.items() if abs(t)<pay or t==TRUE})
    for j in range(len(T)):R[-pay-j]=neg(P.get(j,0))
    C=[tuple(sorted(set(r))) for r in rows if TRUE not in r]
    watch=defaultdict(list)
    for k,c in enumerate(C):
        for t in c:watch[-t].append(k)
    q=deque(range(len(C)))
    queued=set(q)
    while q:
        k=q.popleft()
        queued.remove(k)
        c=C[k]
        w.charge('prop',len(c)**2)
        if any(R[t]==1 for t in c):continue
        unknown=[i for i in c if not R[-i]]
        if len(unknown)>1:continue
        for t in unknown or c:
            if abs(t)>=pay:continue
            z=neg(R[-t])
            for other in c:
                if other!=t:z=dag.apply(z,R[-other])
            a=dag.apply(z,R[t],True)
            if a==R[t]:continue
            proof[t].append((a,c))
            R[t]=a
            for j in watch[t]:
                if j not in queued:
                    q.append(j)
                    queued.add(j)
    return R
def values(dag,U,x):
    for u in U:
        while u>=2:
            i,l,h=dag.nodes[u]
            u=h if x>>(i-1)&1 else l
        yield u
def test(dag,R,P,A,rows,w,D):
    neg=negate(dag)
    bad=[]
    gaps=[]
    X={i:neg(R[-i]) if v else R[i] for i,v in A.items() if i<pay}
    X[TRUE]=1
    for k,row in enumerate(rows):
        z=u=1
        for t in row:
            if pay<=t<TRUE:a=b=neg(P.get(t-pay,0))
            else:
                a=R[-t]
                b=neg(X[t]) if t>0 else X[-t]
            z=dag.apply(z,a)
            u=dag.apply(u,b)
        if z:bad.append((k,z))
        if u:gaps.append((k,u))
    for tag,L in [('conflict',bad),('anchor',gaps)]:
        singles=[j for i,j in enumerate(D) if any(values(dag,[v for _,v in L],1<<i))]
        print(tag,len(L),len(set(v for _,v in L)),len(singles),singles[:10])
    return X,bad,gaps


def witness(dag,u,w):
    assert u
    x=0
    while u>=2:
        w.charge('path',1)
        i,l,h=dag.nodes[u]
        if not l:x|=1<<(i-1)
        u=l or h
    return x
def trace(dag,B,proof,c,x,w):
    paid=set()
    cond=set()
    steps=[]
    seen=set()
    def walk(t):
        if t in seen:return
        w.charge('trace',1)
        if -TRUE<t<=-pay:paid.add(-t-pay)
        elif next(values(dag,[B.get(t,0)],x)):cond.add(t)
        else:
            C=next(row for f,row in proof[t] if next(values(dag,[f],x)))
            for i in C:
                if i!=t:walk(-i)
            steps.append((t,C))
        seen.add(t)
    for t in c:walk(-t)
    return tuple(sorted(paid)),tuple(sorted(cond)),steps
def replay(K,c,J,L,steps):
    assert J and c in K
    known=set(L)|{-j-pay for j in J}
    for t,row in steps:
        assert row in K and t in row
        assert all(-i in known for i in row if i!=t)
        known.add(t)
    assert all(-i in known for i in c)
def strengthen(dag,B,P,proof,bad,rows,H,w):
    K={tuple(sorted(set(r))) for r in rows}
    neg=negate(dag)
    new=Counter()
    for k,u in bad:
        c=tuple(sorted(set(rows[k])))
        while u:
            w.charge('cuts',1,10000)
            x=witness(dag,u,w)
            J,L,steps=trace(dag,B,proof,c,x,w)
            w.charge('proof',len(steps)+1)
            replay(K,c,J,L,steps)
            print("certificate",json.dumps([c,J,L,steps]))
            g=1
            for i in L:g=dag.apply(g,B[i])
            v=g
            for j in J:v=dag.apply(v,neg(P.get(j,0)))
            assert next(values(dag,[v],x))
            H[J]=dag.apply(H.get(J,0),g,True)
            new[len(J)]+=1
            u=dag.apply(u,neg(v))
    neg.cache_clear()
    print('strengthen',len(H),sorted(new.items()),len(dag.nodes),len(dag.ops))
def loop():
    p,D,A,rows,dag,B,T,W,b,F,H=instance()
    w=Work()
    try:
        for i in range(12):
            print('iteration',i)
            dag,Y=compact(dag,B|H)
            B={k:Y[k] for k in B}
            H={k:Y[k] for k in H}
            F={t-pay:u for t,u in B.items() if pay<=t<TRUE}
            P=charge(dag,F,H,W,w)
            proof=defaultdict(list)
            R=reach(dag,B,P,T,rows,w,proof)
            X,bad,gaps=test(dag,R,P,A,rows,w,D)
            print('probe',len(dag.nodes),len(dag.ops))
            if i==11:
                for k,u in gaps:
                    x=witness(dag,u,w)
                    print('failed',k,rows[k],[D[i] for i in bits(x)],[(t,a) for t in rows[k] for a in [list(values(dag,[R[t],R[-t]],x))]])
            if not bad:return p,D,A,rows,dag,B,T,W,b,F,H,P,X,gaps
            strengthen(dag,B,P,proof,bad,rows,H,w)
    finally:print('work',len(dag.nodes),len(dag.ops),dict(w))
if __name__=='__main__':loop()
