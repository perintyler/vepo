from quartet423 import *
def earlier(ts,opt,out,curves,order,h=270,depth=45):
    ids=[group(ts,k) for k in (5,6,7,8)]
    ds=[]
    for i in ids:
        t,old=ts[i]
        free=sum(b for j,b in order[-100:] if i==j)
        d=reverse_slice(t,old,opt,out[i],depth,h,Lim())
        ds.append(d)
        extra=0
        for x in d:extra|=x&~free
        print(t.k,"extra",[(t.keys[b.bit_length()-1],order.index((i,b))+1) for b in onebits(extra)])
    rest=outside_only(curves,ids)
    L=Lim()
    j,layers=linked(ds,opt,rest,depth,h,L)
    assert j==depth
    k=len(layers)-1
    n=depth-k
    q=next(q for q,v in layers[k].items() if v>>n)
    for x,i in zip(q,ids):
        print("end",ts[i][0].k,[(ts[i][0].keys[b.bit_length()-1],order.index((i,b))+1) for b in onebits(x) if order.index((i,b))<542])
    moves=[]
    while k or n:
        if n and layers[k][q]>>(n-1)&1:
            n-=1
            moves.append("outside")
            continue
        def opts():
            for m,x in enumerate(q):
                for b in onebits(x):
                    r=q[:m]+(x^b,)+q[m+1:]
                    if layers[k-1].get(r,0)>>n&1:yield m,b,r
        m,b,q=next(opts())
        k-=1
        moves.append(ts[ids[m]][0].keys[b.bit_length()-1].decode())
    print("sequence",moves[::-1])
if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    ts,curves=make(a,b,c)
    opt,out=outside(curves,Lim())
    earlier(ts,opt,out,curves,saved(ts))
