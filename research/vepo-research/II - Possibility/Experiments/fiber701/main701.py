from probe700 import args
from repair_product import RepairProduct
from fiber701 import Fiber, PriceAtlas
from random import Random
from math import log2,fsum

def build():
    r=RepairProduct(*args())
    p=PriceAtlas(r.items,r.local)
    f=Fiber(p,[len(r.patterns[s]) for s in r.local],r.passive_count)
    return r,p,f
if __name__=='__main__':
    r,p,f=build()
    print("packed",f.stride,dict(f.work))
    h=f.histogram()
    total=sum(k*n for k,n in h.items())
    assert total*r.passive_count==r.inputs and sum(h.values())==p.count
    print("hist",len(h),min(h),h[min(h)],max(h),h[max(h)],total,p.count)
    print("entropy",round(fsum(n*k/total*log2(total/k) for k,n in h.items()),8))
    so=sorted(h,reverse=True)
    for upto in (1,p.count//1000,p.count//100,p.count//10,p.count//2,p.count):
        rem=upto
        a=0
        for k in so:
            t=min(rem,h[k])
            a+=k*t
            rem-=t
            if rem==0:break
        print('top',upto,a,round(a/total,8))
    rng=Random(701)
    tests=0
    for j in [0,1,1480311,1480312,p.count-1]+[rng.randrange(p.count) for _ in range(120)]:
        costs,_=p.select(j)
        n=f.count(costs)
        for x in [0,n-1,rng.randrange(n)]:
            k,alias,idle=f.select(costs,x)
            assert {c for c,d in r.select(k,alias)}==costs
            assert f.rank(costs,k,alias,idle)==x
            tests+=1
        try:f.select(costs,n)
        except ValueError:pass
        else:raise AssertionError
    print("tests",tests,dict(f.work))
