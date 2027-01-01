from itertools import combinations
from collections import Counter
from math import comb
def design(b,e,L,C):
    t=min(C,L)
    b=min(b,e-1)
    k=min(b-1,e-1-b)
    a=min(C,L-t)
    x=min(C,L-t-a)
    w=[0]*(b+1)
    for i in [*range(1,b,2),*range(2,b,2)][:k]:
        w[i]=a if i%2 else x
    pos=0
    pairs=[]
    for i in range(b):
        pairs.append((pos,pos+w[i]+t+w[i+1]))
        pos+=w[i]+t
    return pos+C,pairs
def works(n,Q,C):
    return max(Counter(tuple(a<=i<z for a,z in Q) for i in range(n)).values())<=C
def endpoints(Q):
    return len({i for p in Q for i in p})
def pool(n,L):
    return [(a,z) for a in range(n) for z in range(a+1,min(a+L,n)+1)]
def charge(b,e,L,C):
    n=design(b,e,L,C)[0]+1
    return 2*b*n*sum(comb(len(pool(n,L)),i) for i in range(1,b+1))
cases=[]
budget=0
for b in range(1,5):
    for e in range(2,2*b+1):
        for L in range(1,5):
            for C in range(1,4):
                u=charge(b,e,L,C)
                if u<=110000:cases.append((b,e,L,C,u))
cases.sort(key=lambda t:t[-1])
count=0
for b,e,L,C,u in cases:
    if budget+u>550000:break
    budget+=u
    count+=1
assert budget+160000<=750000
for b,e,L,C,u in cases[:count]:
    n,Q=design(b,e,L,C)
    assert works(n,Q,C) and endpoints(Q)<=e
    P=pool(n+1,L)
    for k in range(1,b+1):
        assert not any(endpoints(p)<=e and works(n+1,p,C) for p in combinations(P,k))
for b in range(1,8):
    for e in range(2,2*b+1):
        for L in range(1,7):
            for C in range(1,4):
                n,Q=design(b,e,L,C)
                assert endpoints(Q)<=e and len(Q)<=b and max(y-x for x,y in Q)<=L
                assert works(n,Q,C)
assert design(8,16,3,2)[0]==22
q=[(0,3),(2,5),(4,7),(6,9),(10,13),(12,15),(16,19),(18,21)]
assert works(21,q,2) and endpoints(q)==16
print("excluded one over",count,"units",budget+160000)
print("endpoint floor example",design(4,6,3,2))

