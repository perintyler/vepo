from linked421 import *
def real(ts,opt,out,lengths,h,depth,order):
    ids=[group(ts,k) for k in lengths]
    tail=order[-depth:][::-1]
    free=tuple(sum(b for i,b in tail if i==j) for j in ids)
    other=[(i,b) for i,b in tail if i not in ids]
    outside=[opt[-1]-sum(ts[i][0].choose(ts[i][1]^ts[i][0].opt)[0] for i in ids)]
    states=[old^t.opt for t,old in ts]
    for i,b in other:
        x=states[i]
        t=ts[i][0]
        states[i]^=b
        outside.append(outside[-1]+t.choose(x^b)[0]-t.choose(x)[0])
    ds=[{x:v for x,v in reverse_slice(*ts[i],opt,out[i],depth,h,Lim()).items() if not x&~f} for i,f in zip(ids,free)]
    L=Lim()
    try:
        at,layers=linked(ds,opt,outside[::-1],depth,h,L)
    except OverflowError:
        print("guard",lengths,h,dict(L))
        return None
    print("reach",lengths,h,at,dict(L))
    if at!=depth:return None
    m=free
    j=len(other)
    k=depth-j
    q=order[:-depth]
    while j or k:
        if j and layers[k][m]>>(j-1)&1:
            j-=1
            q.append(other[j])
        else:
            def choices():
                for i,x in enumerate(m):
                    for b in onebits(x):
                        prev=m[:i]+(x^b,)+m[i+1:]
                        if layers[k-1].get(prev,0)>>j&1:
                            yield i,b,prev
            i,b,m=next(choices())
            k-=1
            q.append((ids[i],b))
    assert sorted(q)==sorted(order)
    print("replay",score(ts,opt,q))
    return q
if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    ts,curves=make(a,b,c)
    opt,out=outside(curves,Lim())
    for h in (270,280,290,300,304):
        z=real(ts,opt,out,(5,6,7),h,100,saved(ts))
        if z:
            print("order",json.dumps([ts[i][0].keys[b.bit_length()-1].decode() for i,b in z]))
            break
