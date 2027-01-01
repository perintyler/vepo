from delay424 import *

def prune(D,depth,anchor=None):
    children=adjacent(D)
    out={}
    for x in sorted(D,key=int.bit_count,reverse=True):
        allowed,cost=D[x]
        if anchor!=None and x&~anchor:continue
        start=1<<(depth-x.bit_count()) if anchor==None or x==anchor else 0
        for y in children[x]:
            if y in out:start|=out[y][0]
        z=start&allowed
        guard=allowed
        d=1
        while d<=depth and z:
            z|=(z>>d)&guard
            guard&=guard>>d
            d*=2
        if z:out[x]=(z,cost)
    return out

def domains(ts,curves,opt,out,h,depth,lengths):
    ids=[group(ts,k) for k in lengths]
    ds=[]
    for i in ids:
        d=reverse_slice(*ts[i],opt,out[i],depth,h,Lim())
        p=prune(d,depth)
        print("domain",ts[i][0].k,len(d),len(p),sum(x.bit_count() for x,_ in p.values()))
        ds.append(p)
    return ids,ds,outside_only(curves,ids)
def coupled(ts,curves,opt,out,h,depth,lengths):
    ids,ds,rest=domains(ts,curves,opt,out,h,depth,lengths)
    L=Lim()
    try:
        j,layers=linked(ds,opt,rest,depth,h,L)
    except OverflowError:
        print("guard",h,dict(L))
        return
    print("result",h,j,dict(L))
    if j==depth:
        order=saved(ts)
        local=len(layers)-1
        final=next(q for q,v in layers[-1].items() if v>>(depth-local))
        for x,i in zip(final,ids):
            t,old=ts[i]
            diff=x^sum(b for k,b in order[-depth:] if k==i)
            print("difference",t.k,[(t.keys[b.bit_length()-1],order.index((i,b))+1) for b in onebits(diff)])
    return j
if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    ts,curves=make(a,b,c)
    opt,out=outside(curves,Lim())
    for h in (270,280,290,298):
        j=coupled(ts,curves,opt,out,h,100,(5,6,7,8))
        if j==None or j==100:break
