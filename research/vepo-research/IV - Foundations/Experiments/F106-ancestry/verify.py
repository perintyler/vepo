from decimal import Decimal as D, getcontext
getcontext().prec=45
from fractions import Fraction as Q
used=0
def reserve(k):
    global used
    assert used+k<=100000
    used+=k

def solve(p,L,N):
    q=1-p
    old=None
    for h in range(1,L+1):
        tree=[None]*(N+1)
        best=[1]*(N+1)
        for size in range(h,N+1):
            reserve(1)
            if h==1:tree[size]=q
            else:tree[size]=q+p*old[size-1]
            reserve(size-h+1)
            best[size]=min(tree[k]*best[size-k] for k in range(h,size+1))
        old=best
        if h not in (1,2,3,4,6,8,10,12,14,16):continue
        reserve(N-h+1)
        size=min(range(h,N+1),key=lambda i:Log(tree[i])/i)
        value=-Log(tree[size])/size
        assert all(tree[i]**size>=tree[size]**i for i in range(h,N+1))
        base=D(p.numerator)/p.denominator
        scale=base**h
        harmonic=1/sum(-1/(1-base**i).ln() for i in range(1,h+1))
        energy=2*scale*(1-base.sqrt())**2/((1-base)*(1-scale.sqrt())**2)
        assert value<=min(energy,harmonic)+D('1e-35')
        # Duplicate optimal component to get between N and 2N nodes.
        pack=size*((N+size-1)//size)
        # d_t = 2^floor(log2 p^(-t/2)), t added edges, cost sum 1/d_t.
        # Hazard loss input to next f <= d_(t+1) p^t pack * value.
        cost=1+2*base.sqrt()/(pack*(1-base.sqrt()))
        loss=pack*value/(2*base.sqrt()*(1-base.sqrt()))
        lower=max(D(0),1-loss)*value/(scale*cost)
        upper=min(harmonic,energy,value*(1+D(h-1)/(N-h+1)))/scale
        print(p,h,size,round(value/scale,7),round(lower,7),round(upper,7))
def Log(q):
    return (D(q.numerator)/q.denominator).ln()
solve(Q(1,4),10,100)
solve(Q(1,2),16,64)
print('charged',used)
