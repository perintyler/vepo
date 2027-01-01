from kernel436 import *
def main():
    ts,order,L=load()
    W=Work()
    U=balanced([per_length(t,L) for t in ts.values()],W)
    a,b=[h[0][0] for h in U],[h[-1][1] for h in U]
    print("work",dict(L),dict(W),flush=True)
    x=get("grid431")
    assert sorted(x)==sorted(order)
    T=Work()
    ss={n:Score(t,T) for n,t in ts.items()}
    score,h,x=optimize(ss,x,[],a,b,T,809)
    r=Random(436)
    for i in range(160):
        if i%4==3:
            d,w=len(x),6
            free=r.sample(x,w)
        else:
            d,w=140,8
            if i%4==0:free=r.sample([s for s in x[-d:] if len(s)==6],w)
            elif i%4==1:free=r.sample(x[-75:],w)
            else:free=r.sample(x[-d:],w)
        _,x=insert(ss,a,b,x,d,free,T,h)
        now,g,x=optimize(ss,x,[],a,b,T,h)
        assert now<=score
        if g<h or i%20==19:print(i,g,dict(T),flush=True)
        h,score=g,now
    V=prefixes(ts,x,L)
    assert sorted(x)==sorted(order)
    gaps=[max(z[0][0]-u,z[-1][1]-v) for z,u,v in zip(V,a,b)]
    assert sum(1<<(10*g) for g in gaps)==score
    print("peak",h,sorted(enumerate(gaps),key=lambda p:-p[1])[:15])
    compare(V,U)
    print("witness",json.dumps([s.decode() for s in x]))
if __name__=="__main__":main()
