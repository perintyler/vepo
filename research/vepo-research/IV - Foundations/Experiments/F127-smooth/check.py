from fractions import Fraction as F
from itertools import product, combinations
from math import prod, comb
charge = 0
n=6
q=[F(1,d) for d in [3,4,5,8,15,88]]
v=[(1-t)/t for t in q]
cube=list(product([-1,1],repeat=n))
for k in [2,3,4,5]:
    bill=5*4**n+30*2**n
    assert charge+bill<=150000
    charge+=bill
    r=k//2
    def val(x):
        return (1-sum((i+1)*x[i] for i in range(n-1)))**(2*r) * (x[-1] if k%2 else 1)
    def ext(p):
        return sum(val(x)*prod(t if b else 1-t for b,t in zip(x,p)) for x in product([0,1],repeat=n))
    g={y:ext([t*(1+b) for t,b in zip(q,y)]) for y in cube}
    assert min(g.values())>=0
    A={S:sum(t*prod(y[i] for i in S) for y,t in g.items())/2**n
       for j in range(n+1) for S in combinations(range(n),j)}
    assert A[()]==ext(q)
    assert all(a==0 for S,a in A.items() if len(S)>k)
    B=[sum(a*prod(v[i] for i in S) for S,a in A.items() if len(S)==j) for j in range(k+1)]
    assert sum(B)==val((1,)*n)
    assert sum(a*a for a in A.values())<=9**k*A[()]**2
    if k%2:
        x=-1/max(v)
        assert sum(b*x**j for j,b in enumerate(B))==ext([t+x*(1-t) for t in q])>=0
        assert B[-1]<=sum(abs(b)*max(v)**(k-j) for j,b in enumerate(B[:-1]))
    print(k,"g0",A[()],"p1",sum(B),"top",B[-1])
for n in [8,32,128,512,2048]:
    assert charge+n<=180000
    charge+=n
    # single unusually small kill probability alongside fair bits
    D=1+(n-1)
    assert F(1,n*D)==F(1,n*n)
    print(n,"third order upper from x_last Q^2",F(1,n*D))
print("charged",charge)
