from dd665 import *
def sweep(C,T,w):
    support=set().union(*C)
    order=[]
    for group,rows in components(C):
        rest=set(group)
        while rest:
            def key(r):
                after=rest-{r}
                w.charge('cost',sum(map(len,rows)))
                return (sum(bool(e&after) and bool(e-after) for e in rows),-sum(r in e for e in rows),r)
            r=min(rest,key=key)
            order.append(r)
            rest.remove(r)
    assert set(order)==support
    hits=defaultdict(int)
    for i,c in enumerate(sorted(C,key=sorted)):
        for r in c:hits[r]|=1<<i
    left=0
    future={}
    for r in reversed(order):future[r]=left;left|=hits[r]
    states={left:(1,0,1,0)}
    peak=1
    for i,r in enumerate(order):
        out={}
        for pending,(n,k,t,x) in states.items():
            for b in [0,1]:
                w.charge('arcs',1,400000)
                q=pending&~hits[r] if b else pending
                if q&~future[r]:continue
                if q not in out:w.charge('states',1,150000)
                total,cost,ties,y=out.get(q,(0,len(T)+1,0,0))
                if k+b<cost:cost,ties,y=k+b,t,x|(b<<i)
                elif k+b==cost:ties+=t
                out[q]=(total+n,cost,ties,y)
        states=out
        peak=max(peak,len(states))
    assert states.keys()=={0}
    n,k,t,x=states[0]
    z={r for i,r in enumerate(order) if x>>i&1}
    assert len(z)==k and all(z&c for c in C)
    return (n,k,t),z,peak
def validate():
    data=dict(data665())|dict(data665("more"))
    prev=readresults()
    for p,V,B,T,D in trials():
        C=data[p]
        assert all(any(e<=c for e in C) for c in prev[p])
        w=Work()
        actual,z,peak=sweep(C,T,w)
        assert actual==count(C,Work())
        print('compare',p,actual,peak,dict(w))
        print('choice',json.dumps([p,sorted(z)]))

if __name__=='__main__':validate()
