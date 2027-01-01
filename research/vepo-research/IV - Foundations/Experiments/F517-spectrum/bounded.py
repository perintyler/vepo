from fractions import Fraction as Q
from itertools import product
units=0
def charge(u):
    global units
    assert units+u<=500000
    units+=u
def check_uniform(n,k):
    # A = 2J/k-I. Eigenvalues on a reader +/-1.
    lam=Q(2*n,k)-1
    assert 2/(1+lam)==Q(k,n)
    for y in product((-1,1),repeat=n):
        charge(n+2)
        score=(1+Q(sum(y)**2*2,n*k)-1)/(1+lam)
        assert score==Q(sum(y)**2,n*n)
for n in range(2,10):
    for k in range(2,n+1):
        check_uniform(n,k)
for m in range(2,7):
    # two groups and all crossing pairs, A has zero diagonal
    # within-group (J-I)/(m-1), crossing block J
    lam=m+1
    assert 2*Q(1,1+lam)==Q(2,m+2)
    lo=hi=0
    for y in product((-1,1),repeat=2*m):
        charge(8)
        a,b=sum(y[:m]),sum(y[m:])
        s=(1+(Q(a*a+b*b-2*m,m-1)+2*a*b)/(2*m))/(1+lam)
        lo=min(lo,s)
        hi=max(hi,s)
    assert lo==Q(2-m,m+2) and hi==1
    print(m,lo,hi)
print("units",units)
