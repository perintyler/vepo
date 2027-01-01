from pin418 import *
def meet(sub,curves,target,L):
    rng=Random(418)
    items=[]
    for i,((t,old),c) in enumerate(zip(sub,curves)):
        v,z,q=min(beam(t,old,c,96,r,L) for r in [False,True])
        if v>20:print("loss",t.k,v)
        items.append(([(i,x) for x in q],c,pathcost(t,old,q)))
    choices=[]
    for r in range(12):
        if r:rng.shuffle(items)
        v=items
        while len(v)>2:
            v=[combine_orders(a,b,L) for a,b in zip(v[::2],v[1::2])]+(v[-1:] if len(v)%2 else [])
        (x,c,a),(y,d,b)=v
        h,total,path=grid(a,b,target,L)
        seq=[x[i-1] if i>u else y[j-1] for (u,w),(i,j) in zip(path,path[1:])]
        choices.append((h,total,seq))
    h,z,seq=min(choices)
    costs=sequence(seq,sub)
    e=[v-u for v,u in zip(costs,target,strict=True)]
    assert h==max(e)
    print("endpoint",h,e.index(h),sum(e),sorted(enumerate(e),key=lambda p:-p[1])[:6])
    return seq

if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    ts,curves=make(a,b,c)
    L=Lim()
    opt,_=outside(curves,L)
    chosen=pin(ts,598,NAMES5,L)
    order=[]
    for sub,u,target in limits(ts,chosen,opt):
        order.extend(meet(sub,u,target,L))
    print("joint",score(ts,opt,order),dict(L))
    print("order",json.dumps([ts[i][0].keys[x.bit_length()-1].decode() for i,x in order]))
