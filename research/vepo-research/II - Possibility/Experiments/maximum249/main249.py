from search249 import *
if __name__=='__main__':
    donors,_=inputs(sys.argv[1:])
    w=Work()
    paths,D,B,u,uses=generate([d for r,d in donors],w)
    S,A=make(D,B)
    g=Graph(S,A,True,None,w)
    w['compiled']=w['edges']
    X=[tuple(row.index(row[j])for row in D)for j in range(12)]
    L,R=sorted(partition(S,A,w),key=lambda Q:not inside(X[0],Q))
    print('discovery',w)
    for P,Q in [(L,L),(R,R),(L,R)]:
        seed=max((size(route(x,y,A)),x,y)for x in X for y in X if inside(x,P)and inside(y,Q))
        try:
            d,x,y=maximize(g,P,Q,seed,w)
        except OverflowError:
            print('cap',w,flush=True)
            raise
        assert valid(x,u,uses)and valid(y,u,uses)
        assert inside(x,P)and inside(y,Q)
        plan=route(x,y,A)
        assert size(plan)==d
        assert all(valid(z,u,uses)for z in one(x,y,plan))
        print(seed[0],d,[q for q in plan if len(q)>1],w,flush=True)
        print(x,y)
