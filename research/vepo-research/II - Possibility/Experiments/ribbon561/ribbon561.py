from rob560 import *
def certify(table,cap,P,end):
    best=None
    for h in sorted(k for k in table if k<0):
        v,n,y=table[h]
        cost=v-h*P
        if best is None or cost<best[0]:best=(cost,n,y,h)
        elif cost==best[0]:best=(cost,n+best[1],y,h)
    for B in range(end+1):
        if B in table:
            v,n,y=table[B]
            cost=v-B*P
            if best is None or cost<best[0]:best=(cost,n,y,B)
            elif cost==best[0]:best=(cost,n+best[1],y,B)
        if best is not None and best[0]+B*P<=cap:
            yield (B,*best)
def report(table,cap,P,end,N):
    assert table[0][0]==table[end][0]==0
    A=list(certify(table,cap,P,end))
    intervals=[]
    for b,*_ in A:
        if intervals and b==intervals[-1][1]+1:intervals[-1][1]=b
        else:intervals.append([b,b])
    Q={h for b,v,n,y,h in A}
    assert set([0,end])<=Q
    print('budgets',len(A),end+1,len(intervals),'costs',len(Q),len({v for b,v,n,y,h in A}),'ties',sum(n>1 for b,v,n,y,h in A),max(n for b,v,n,y,h in A))
    print('ranges',intervals[:10],intervals[-5:])
    print('saving',max(-v/N for b,v,n,y,h in A if b<end),'digest',digest(A))
    print('middle',[(b,h,n,-v/N) for b,v,n,y,h in A if b==820])
    return A
def full():
    p,r,z,N,dual,c,d,cap,free,fixed,V,R,B=prep()
    w=Work()
    G=list(local(p,r,z,c,d,fixed,V,R,B,w))
    price=r.lines[81][0]
    P=int(price*N)
    end=r.lines[80][2]-r.lines[81][2]
    table=allweights(G,cap,w)
    print('table',len(table),dict(w))
    A=report(table,cap,P,end,N)
    x=r.model(z,Work())
    Q=[min(A,key=lambda a:abs(a[0]-end//2)),max(A,key=lambda a:a[2]),next(a for a in A if a[0]==820)]
    for b,v,n,y,h in Q:
        model={i:t^bool(y>>i&1) for i,t in x.items()}
        mask=sum(1<<i for i,t in enumerate(labels(p.chunks,model)) if t!=r.target[i])
        assert r.model(mask,w)==model
        assert sum(d[i] for i in bits(z^mask))==h<=b
        U=sum(length*(p.a.total-k if t else k) for (*_,length,k),t in zip(p.chunks,labels(p.chunks,model)))
        assert U*price.denominator==v+dual+820*P
        full=lift(p.a.atlas,{i:model[i] for i in p.a.source},p.a.archive)
        image=observe(p.a.atlas.paths,p.a.atlas.materialize(full),Work())
        print('sample',b,h,n,fingerprint(image))
if __name__=='__main__':full()
