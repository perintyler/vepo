from itertools import combinations_with_replacement
from math import comb as C,prod,sqrt
from fractions import Fraction as Q
from collections import defaultdict
used=0
def charge(n):
    global used
    if used+n>165000:raise ValueError((used,n))
    used+=n
def allocations(sizes,left):
    if not sizes:
        if left==0:yield ()
        return
    for j in range(max(0,left-sum(sizes[1:])),min(sizes[0],left)+1):
        for rest in allocations(sizes[1:],left-j):
            yield (j,)+rest
def evaluate(L,n):
    h,r=divmod(n,L)
    sizes=(h,)*L+((r,) if r else ())
    profiles=[defaultdict(Q),defaultdict(Q)]
    signs=[[(-1)**((a&b).bit_count()%2) for b in range(L)] for a in range(1,L)]
    def numer(counts,row):
        return sum((s-2*x)*v for s,x,v in zip(sizes,counts,row))
    den=Q(n*L*h,n-1)
    for counts in allocations(sizes,n//2):
        charge(L+2)
        nums=[numer(counts,row) for row in signs]
        if nums[0]<0:continue
        q=[Q(v*v,den) for v in nums]
        choices=[max((z for z in q if z<=1),default=min(q)),
                 min((z for z in q if z>=1),default=max(q))]
        mult=prod(C(s,c) for s,c in zip(sizes,counts))
        for j,best in enumerate(choices):
            if q[0]==best:
                profiles[j][counts]+=Q(mult*(L-1)*(1 if nums[0]==0 else 2),C(n,n//2)*q.count(best))
    def moment(dist,degree):
        return sum(w*numer(state,signs[0])**degree for state,w in dist.items())
    assert all(sum(d.values())==1 for d in profiles)
    low,high=[moment(d,2) for d in profiles]
    if not low<=den<=high:
        print('no calibration',L,n,low,den,high)
        return
    beta=(den-low)/(high-low) if high!=low else 0
    dist=defaultdict(Q)
    for d,coef in zip(profiles,(1-beta,beta)):
        for state,w in d.items():
            dist[state]+=w*coef
    assert moment(dist,2)==den
    value=float(moment(dist,1))*sqrt(n-1)/n
    p=Q(n,2*(n-1))
    peaks=[]
    for k in (2,3,4):
        tests=list(allocations(sizes,k))
        # Translations preserving the first character
        def relabel(t,v):
            return tuple(t[z^v] for z in range(L))+t[L:]
        tests=[t for t in tests if t==min(relabel(t,v) for v in range(0,L,2))]
        charge(len(tests)*len(dist))
        peak=0
        for t in tests:
            denom=prod(C(s,b) for s,b in zip(sizes,t))
            risk=0
            for c,w in dist.items():
                zero,one=1,0
                for x,y,b in zip(sizes,c,t):
                    if b:
                        no=C(x-y,b)
                        zero,one=zero*no,one*no+zero*y*C(x-y,b-1)
                risk+=one*w/denom
            if k==2:assert risk==p
            peak=max(peak,risk)
        peaks.append(peak)
    print(L,n,len(dist),beta,round(value,6),*peaks,max(peaks)<=p,used)
for n in (12,14,16,24,26,32,34): evaluate(4,n)
evaluate(8,16)
