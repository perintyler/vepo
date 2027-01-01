from fractions import Fraction as F
used=0
def reserve(n):
    global used
    assert n+used<=65000
    used+=n
def logs(q):
    z=(1-q)/(1+q)
    v=z
    a=0
    for i in range(15):
        a+=2*v/(2*i+1)
        v*=z*z
    return a,a+2*v/(31*(1-z*z))
def solve(p,L,N,lo,hi):
    # Exact numerator recurrence. Give every policy N-size denominator even on unused slots.
    reserve(16*N)
    b=p.denominator
    powers=[b**i for i in range(N+1)]
    assert p.numerator==1
    for h in range(1,L+1):
        tree=powers.copy()
        best=powers.copy()
        for i in range(h,N+1):
            reserve(i-h+2)
            tree[i]=(b-1)*powers[i-1]+(old[i-1] if h>1 else 0)
            best[i]=min(tree[j]*best[i-j] for j in range(h,i+1))
        old=best
    size=L
    for j in range(L+1,N+1):
        if F(tree[size],powers[size])**j > F(tree[j],powers[j])**size:
            size=j
    low,high=logs(F(tree[size],powers[size]))
    low/=size
    high/=size
    # upper bound for sqrt p
    r=F(1,2) if b==4 else F(707107,1000000)
    assert r*r>=p
    pack=size*((N+size-1)//size)
    cost=1+2*r/(pack*(1-r))
    loss=pack*high/(2*r*(1-r))
    lower=(1-loss)*low/(p**L*cost)
    upper=high*(1+F(L-1,N-L+1))/p**L
    print(p,L,N,size,float(lower),float(upper))
    assert lower>lo and upper<hi
solve(F(1,4),6,100,F(3934,10000),F(4332,10000))
solve(F(1,2),10,64,F(1981,10000),F(2560,10000))
print('charged',used)
