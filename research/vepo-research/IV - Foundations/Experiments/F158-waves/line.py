from math import log2,ceil,isqrt
from fractions import Fraction as F
from random import Random
rng=Random(158)
units=0
for n in [4096,16384]:
    t=ceil(log2(n)+log2(log2(n)))
    w=isqrt(t)
    s=t-w
    windows=[(i-w+1,i) for i in range(s,n,s)]
    for R in [2,3,5]:
        a=[]
        p=F(4*t)
        for _ in range(R-1):
            j=int(log2(p))
            a.insert(0,j)
            p=j+p/2**j
        x=[0]+[rng.randrange(2) for _ in range(n-1)]+[0]
        probes=set()
        failed=[]
        cuts={0,n}
        for j,(l,u) in enumerate(windows):
            found=False
            for size in a:
                ask=range(l,min(u+1,l+size))
                probes.update(ask)
                zeros=[i for i in ask if not x[i]]
                if zeros:
                    cuts.add(zeros[0])
                    found=True
                    break
                l+=len(ask)
            if not found:failed.append(j)
        for j in failed:
            lo=windows[j-1][0] if j else 1
            hi=windows[j+1][1] if j+1<len(windows) else n-1
            probes.update(range(lo,hi+1))
            cuts.update(i for i in range(lo,hi+1) if not x[i])
        def span(z):
            k=sorted(z)
            return max(b-a for a,b in zip(k,k[1:]))
        assert all(not x[i] for i in cuts)
        assert cuts-{0,n}<=probes
        assert (span(cuts)<=t)==(span(i for i,v in enumerate(x) if not v)<=t)
        print(n,R,t,w,a,len(probes),len(failed),span(cuts))
        units+=6*n
        assert units<=400000
print('units',units)
