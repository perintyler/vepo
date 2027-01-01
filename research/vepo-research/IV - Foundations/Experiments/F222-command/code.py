from math import comb,ceil,log2
from itertools import combinations
ops=0
def step():
    global ops
    assert ops<180000
    ops+=1
def rank(C):
    return sum(comb(x,i+1) for i,x in enumerate(C))
def unrank(M,v,R):
    C=[]
    for i in range(v,0,-1):
        while comb(M-1,i)>R:M-=1
        C.append(M-1)
        R-=comb(M-1,i)
        M-=1
    return tuple(reversed(C))
for M in range(2,16):
    for v in range(M+1):
        for C in combinations(range(M),v):
            step()
            z=rank(C)
            assert 0<=z<comb(M,v) and unrank(M,v,z)==C
for M in range(2,361):
    for B in range(M+1):
        step()
        v=B*B//(16*M)
        if not v:continue
        bits=(comb(M,v)-1).bit_length()
        h=0
        u=v
        while u>1:
            h+=u
            u=(u+1)//2
        assert bits+h<=B
        assert log2(M/v)<=6+2*log2(M/(B+1))
print(ops)
