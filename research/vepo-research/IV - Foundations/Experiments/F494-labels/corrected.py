from fractions import Fraction as F
from math import prod,comb,exp
used=0
def charge(n):
    global used
    assert used+n<=749900
    used+=n

def product(S,z):
    charge(len(S)+1)
    return prod((F(j-z,j+z) for j in S),start=F(1))

def probe(S,H):
    # Integral of majority loss minus its value at zero against the kernel.
    n=(H-1)//2
    c=F(-H*comb(2*n,n),2*4**n)
    charge(n+1)
    return c*sum((-1)**i*comb(n,i)*product(S,2*i+1)/((2*i+1)*(2*i+2)**3)
                 for i in range(n+1))

def check(m,l):
    S=sorted(set(range(1,l+1))|set(range(2,m+1,2)))
    A=sum(F(2,j) for j in S)
    D=exp(float(A))
    assert all(product(S,j)==0 for j in S)
    assert product(S,0)==1
    for j in S:
        rest=[i for i in S if i!=j]
        # functional which isolates the j-th coefficient
        assert all(bool(t*product(rest,t))==(t!=0 and t not in rest) for t in range(m+1))
    print(m,l,round(D/(m*(l+1)),5),[round(float(probe(S,H)),8) for H in (1,9,65,257)])
for m in (2,4,8,16):
    for l in sorted({0,1,m//2,m}):check(m,l)
for S in ((3,11,18,19),(1,2,4,8,16),(2,3,5,7,11,13)):
    print(S,round(float(probe(S,257)),9))
assert probe([1,3,5,7,9],9)==0
print('charged incl replay',used*2)
