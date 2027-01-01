from math import log2
from fractions import Fraction as F
from itertools import product
charge=0
N=128
A=[None]+list(map(F,range(1,N+1)))
A[0]=F(0)
history=[None,A]
for r in range(2,8):
    charge+=N*(N+1)//2
    assert charge<=90000
    B=[F(0)]
    for s in range(1,N+1):
        v=min(F(i)+A[s-i]/2**i for i in range(1,s+1))
        assert 1<=v<=A[s] and B[s-1]<=v<=B[s-1]+1
        assert log2(A[s])-1e-12<=v<=log2(A[s])+2+1e-12
        B.append(v)
    history.append(B)
    A=B
    print(r,'D(128)',float(A[128]),'D(16)',float(A[16]))
# Brute force compositions independently. Include schedules of fewer than R batches.
for s in range(1,12):
    best=[F(s)]*8
    for bits in product([0,1],repeat=s-1):
        starts=[0]+[i+1 for i,z in enumerate(bits) if z]+[s]
        cost=sum(F(y-x,1<<x) for x,y in zip(starts,starts[1:]))
        for r in range(len(starts)-1,8):
            best[r]=min(best[r],cost)
        charge+=20
    assert all(best[r]==history[r][s] for r in range(1,8))
assert charge<120000
# Check null potential drift before the crossing, variance via the squared
# likelihood martingale of an all-zero trial.
for ell in [3,7,16,32]:
    for R in range(1,8):
        D=history[R][ell]
        def U(d,r):
            return min(2**d,history[r][ell-d]/D) if r else 2**d
        assert U(0,R)==1
        for r in range(1,R+1):
            for d in range(ell):
                for b in range(1,ell-d+1):
                    charge+=1
                    assert charge<220000
                    h=F(1,1<<b)
                    after=U(d+b,r-1) if d+b<ell else 0
                    assert U(d,r)<=F(b)/D+h*after
                    assert h*(1-h)*after**2<=(2**b-1)*4**d
print('charged',charge)
