from fractions import Fraction as F
from math import comb,log,sqrt
used=0
def charge(n):
    global used
    assert used+n<=750000
    used+=n

# Count evidence under both hypotheses with odds 3^z and no other normalization.
def solve(h):
    A=4**h
    cap=10*h+12
    charge((cap+1)**2+2*(cap+1)*(cap+2)//2)
    ways=[3**i for i in range(cap+1)]
    best=[]
    for z in range(cap+1):
        risk=F(A,1+ways[z])
        optimum=(risk,0)
        for m in range(cap):
            if m>=z and (m-z)%2==0:
                plus=(m-z)//2
                # additional observation reduces error only at exact tie
                risk-=F(A*comb(m,plus)*ways[m-plus],2*4**m*(1+ways[z]))
            optimum=min(optimum,(risk+m+1,m+1))
        best.append(optimum)
    single=best[0]
    # Ignoring existing information yields the single-batch bound at any state.
    assert single[0]<cap and all(v<=single[0] for v,m in best)
    def first(k):
        total=F(k)
        cont=F(0)
        for j in range(k+1):
            weight=F(comb(k,j)*(ways[j]+ways[k-j]),2*4**k)
            v,m=best[abs(2*j-k)]
            total+=weight*v
            cont+=weight*(m>0)
        return total,k,cont
    two=min(first(k) for k in range(cap+1))
    assert two[0]<=single[0]
    if h==0:
        assert two==(F(1,2),0,0)
    else:
        T=h*log(4)
        D=log(3)/2
        scale=sqrt(.75)*log(3)*sqrt(T*log(T))/D**1.5
        print(h,single[1],round(float(single[0]),4),two[1],round(float(two[0]),4),
              round(float(two[2]),4),round((float(two[0])-T/D)/scale,4))
    return two
for h in (0,2,4,8,12,16,24,32):
    solve(h)
print('charged incl replay',used*2)
