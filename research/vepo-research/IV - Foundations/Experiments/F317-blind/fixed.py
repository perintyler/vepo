from fractions import Fraction as Q
from math import comb
used=0
def reserve(c):
    global used
    assert used+c<=1400000
    used+=c

for n in range(1,6):
    size=1<<n
    def rank(rows):
        basis={}
        for v in rows:
            v=list(map(Q,v))
            reserve(size)
            for i in range(size):
                a=v[i]
                if not a:continue
                if i not in basis:
                    basis[i]=[z/a for z in v]
                    break
                reserve(size)
                v=[x-v[i]*y for x,y in zip(v,basis[i])]
        return len(basis)
    H=[[int(x.bit_count()==j) for x in range(size)] for j in range(n+1)]
    A=[];B=[];C=[]
    for b in range(n):
        masks=[x for x in range(size) if x.bit_count()==b]
        for t in range(1,size):
            upper=lambda x,m: int((t&m)&x==t&m)
            lower=lambda x,m: int((x&m)&t==t)
            reserve(size*len(masks))
            row=[sum(upper(x,m)-lower(x,m) for m in masks) for x in range(size)]
            B.append(row)
            if b==n-1:
                A.append(row)
                C.append([sum(lower(x,m) for m in masks) for x in range(size)])
    assert size-rank(A)==comb(n,n//2)
    r=rank(H+A)
    assert size-r==comb(n,n//2)-1 and rank(H+B)==r and rank(H+C)==size
    print(n,size-r)
def monotone(n):
    for f in range(1<<(1<<n)):
        y=[f>>x&1 for x in range(1<<n)]
        if all(y[x]<=y[x|1<<i] for x in range(1<<n) for i in range(n)):yield y
P=[4+(-1)**((x&3).bit_count())-(-1)**((x&5).bit_count()) for x in range(8)]
assert min(P)>0 and sum(P)==32
for y in monotone(3):
    for b in range(4):
        reserve(64)
        assert sum((v-4)*(y[x|7^m]-y[x&m]) for x,v in enumerate(P) for m in range(8) if m.bit_count()==b)==0
print("mass / 32",P,"AND fixed risk numerator",[sum(v for x,v in enumerate(P) if x&m==m) for m in [3,5,6]])
print("units",used)

