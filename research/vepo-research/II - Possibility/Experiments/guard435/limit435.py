from guard435 import *
if __name__=="__main__":
    ts,order,L=load()
    a,b=costs(ts,L)
    O=outside(ts,6,L)
    print("work",ts[6].opt.bit_count(),dict(L),flush=True)
    def test(h,edges):
        W=Work()
        try:far=project(ts[6],a,b,O,100,h,edges,W)
        except OverflowError:
            print("cap",h,edges,dict(W))
            raise
        print(h,edges,far,dict(W),flush=True)
        return far==100
    for h in [600,620,650]:
        for e in [True,False]:assert not test(h,e)
    for e in [True,False]:
        lo,hi=650,809
        while lo+1<hi:
            mid=(lo+hi)//2
            if test(mid,e):hi=mid
            else:lo=mid
        print("threshold",e,hi)
