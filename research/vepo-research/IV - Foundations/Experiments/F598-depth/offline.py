from collections import Counter
from math import isqrt
def ceil(a,b):return (a+b-1)//b
def single(b,r):
    p=(b*b-1).bit_length()
    D=1<<p
    t=b-p
    if r<=D:return r*(t+1)
    return D*min(1<<t,1+r//ceil(D,t))
def terminal(b,A,q,r,M):
    H=1<<b
    if q*r<=A*b:return "sweep",A+q*r
    if b*r<=H:return "own",min(A,q//b)*M
    if q*q<=b*A*A:
        n=min(A,q*r//(b*b))
        cap=r//ceil(n*b,q)
        return "reuse",n*single(b,cap)
    s=min(b-(b**3-1).bit_length(),(q-b)//A-2)
    assert s>0 and s*A+(b-s)*ceil(A,b)<=q
    D=1<<(b-s)
    assert D*b<=r
    return "pad",A*D*min(1<<s,1+r//ceil(D,s))
def test(b,d,r,m):
    H=1<<b
    assert m>=d*b
    if r in (1,2):M,a=(b+1 if r==1 else 2*b),r
    else:
        assert r>=H
        p=(b*b-1).bit_length()
        D=1<<p
        M,a=H,max(D,ceil(D,b-p)*((1<<(b-p))-1))
    T=min(M**d,m*r+1)
    J=1
    z=M
    while z<T:
        J+=1
        z*=M
    if J<=2:return "base",T,T
    if m<=J*b*isqrt(b):
        p=(m**3-1).bit_length()
        B=1<<p
        assert B<=r and p<=b*(J//2)
        c=b*(J-J//2)
        h=m-p
        L=min((1<<(J*b-p))-1,r*(1<<c)//((ceil(B,h)<<c)+B))
        return "mixed",B*(L+1),T
    A=ceil(T,M)
    g=r//a
    assert g>0
    e=0
    n=A
    for i in range(J-1):
        n=ceil(n,M)
        e+=b*ceil(n,g)
    assert n==1 and e<m
    mode,got=terminal(b,A,m-e,r,M)
    return mode,got,T
cases=[]
for b in (128,256,512):
    for d in (3,5,11,30):
        H=1<<b
        for r in (1,2,H,H**2,H**(d-1)):
            M=b+1 if r==1 else 2*b if r==2 else H
            for m in (b*d,b*d*isqrt(b)+1,H**(d//2),M**d//r,
                      M**(d-1)*isqrt(b),M**(d-1)*b//2):
                if m>=b*d:cases.append((b,d,r,m))
units=sum(200+10*d for b,d,r,m in cases)+20000
assert units<=750000
counts=Counter()
for b,d,r,m in cases:
    mode,n,t=test(b,d,r,m)
    assert 0<n<=t and n*2>=t,(b,d,mode,n.bit_length(),t.bit_length())
    counts[mode]+=1
for b in (8,16,32,64):
    d=b*b
    assert (2*b)**d*2**(b//2)<(2*b+1)**d
print("cases",len(cases),"branches",sorted(counts.items()),"units",units)
