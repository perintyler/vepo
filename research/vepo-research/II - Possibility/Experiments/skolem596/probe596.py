from dom596 import *
def reach(dag,B,P,T,rows,w):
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
        print(tag,len(L),len(set(v for _,v in L)),[k for k,v in L][:40],len(singles),singles[:40])
    return X,bad,gaps

def main():
    p,D,A,rows,dag,B,T,W,b,F,H,P=lower()
    dag.ops.clear()
    w=Work()
    try:
        R=reach(dag,B,P,T,rows,w)
        print('propagated',sum(v!=0 for v in R.values()),len(dag.nodes),len(dag.ops),dict(w))
        X,bad,gaps=test(dag,R,P,A,rows,w,D)
    finally:print('probe',len(dag.nodes),len(dag.ops),dict(w))
if __name__=='__main__':main()
