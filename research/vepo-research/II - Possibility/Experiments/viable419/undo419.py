from price419 import *
def dual(A,B,opt,rest,h,depth,L):
    z={(0,0):1}
    ua=ub=0
    for key in A:ua|=key
    for key in B:ub|=key
    tables=[inverse([v-opt[-1-i-j] for j,v in enumerate(rest[::-1][:depth+1-i])]) for i in range(depth+1)]
    for i in range(depth+1):
        a,m=tables[i]
        new=defaultdict(int)
        for (x,y),seed in z.items():
            L.add("pairs",1)
            if L["pairs"]>150000:raise OverflowError
            good=m[bisect_right(a,h-A[x][1]-B[y][1])]
            s=flood(seed,good)
            if s>>(depth-i):return True
            if not s:continue
            for p,q,D,u in ((x,y,A,ua),(y,x,B,ub)):
                L.add("edges",(u^p).bit_count())
                for b in onebits(u^p):
                    if p^b in D:
                        key=(p^b,q) if D is A else (q,p^b)
                        new[key]|=s
            if len(new)>50000:raise OverflowError
        z=new
        if not z:return False
    return False
def survive(data,d):
    return any(v>>(d-x.bit_count()) for x,(v,c) in data.items())
def threshold419(lo,hi,test):
    assert test(hi)
    while lo+1<hi:
        mid=(lo+hi)//2
        if test(mid):hi=mid
        else:lo=mid
    return hi
if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    ts,curves=make(a,b,c)
    opt,out=outside(curves,Lim())
    ids=[next(i for i,(t,old) in enumerate(ts) if t.k==n) for n in (5,7)]
    r=[0]
    for i,v in enumerate(curves):
        if i not in ids:r=conv(r,v,Lim())
    def slices(j,h):
        l=Lim()
        data=reverse_slice(*ts[ids[j]],opt,out[ids[j]],100,h,l)
        print("single",j,h,len(data),max(x.bit_count()+v.bit_length()-1 for x,(v,z) in data.items()))
        return data
    def check(h):
        l=Lim()
        A,B=[slices(j,h) for j in range(2)]
        try:
            ok=dual(A,B,opt,r,h,100,l)
            print("dual",h,ok,dict(l))
            return ok
        except OverflowError:
            print("guard",dict(l))
            raise
    bound=threshold419(231,304,lambda h:survive(slices(1,h),100))
    print("min7",bound)
    print("min57",threshold419(bound-1,304,check))
