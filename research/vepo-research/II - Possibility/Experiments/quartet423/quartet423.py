from real421 import *

def inspect(ts,opt,out,curves,lengths,h,depth):
    ids=[group(ts,k) for k in lengths]
    tail=saved(ts)[-100:]
    free=tuple(sum(b for i,b in tail if i==j) for j in ids)
    ds=[reverse_slice(*ts[i],opt,out[i],depth,h,Lim()) for i in ids]
    rest=outside_only(curves,ids)
    for filt in [False,True]:
        d=[{x:v for x,v in D.items() if not filt or not x&~f} for D,f in zip(ds,free)]
        L=Lim()
        try:
            j,layers=linked(d,opt,rest,depth,h,L)
        except OverflowError:
            print("guard",h,filt,dict(L))
            return None
        print("joint",h,filt,j,dict(L))
        if not filt and j<depth:return False
    return True

if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    ts,curves=make(a,b,c)
    opt,out=outside(curves,Lim())
    for h in [270,284,295,298]:
        if inspect(ts,opt,out,curves,(5,6,7,8),h,45)!=False:break
