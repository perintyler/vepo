from math import comb, ceil, log, log2
from fractions import Fraction
from collections import Counter
import sys
print(sys.version)
ct=Counter()
def v(p,h,b,k):
    if h<=k or p-h<=b:return comb(p,h)
    return sum(comb(h+b-k,b-j)*comb(p-h-b+k,k-j) for j in range(1+min(k,b)))
def central(p,b,k):
    if b+k>=p:return Fraction(1)
    h=(p-b+k)//2
    return Fraction(comb(p,h),v(p,h,b,k))
for p in range(1,31):
    for b in range(p+1):
        for k in range(p+1):
            assert central(p,b,k)==max(Fraction(comb(p,h),v(p,h,b,k)) for h in range(p+1))
            ct['params']+=1
            if p>8:continue
            if b+k>=p:
                ct['zero']+=1
                continue
            count=0
            for h in range(p+1):
                t=0 if h<=k else p if p-h<=b else h+b-k
                unseen={i for i in range(1<<p) if i.bit_count()==h}
                sets=[]
                for mask in range(1<<p):
                    if mask.bit_count()!=t:continue
                    ct['checks']+=len(unseen)
                    cover={i for i in unseen if (mask&~i).bit_count()<=b and (i&~mask).bit_count()<=k}
                    assert len(cover)==v(p,h,b,k)
                    sets.append(cover)
                while unseen:
                    best=max(sets,key=lambda z:len(z&unseen))
                    assert best&unseen
                    unseen-=best
                    count+=1
            R=central(p,b,k)
            assert R<=count<=(p+1)*ceil(float(R)*(1+p*log(2)))
            if p==8 and (b,k) in [(0,0),(1,1),(2,2),(2,1),(1,0)]:print(p,b,k,R,count)
assert ct['checks']<=3000000
print(ct)
