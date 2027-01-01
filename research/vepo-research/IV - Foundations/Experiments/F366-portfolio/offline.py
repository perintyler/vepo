from functools import cache
from itertools import product
from math import comb
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n
def splits(k,b):
    if k==1:
        yield (b,)
    else:
        for i in range(b+1):
            for tail in splits(k-1,b-i):yield (i,)+tail
@cache
def direct(k,B):
    if not k or not B:return 1
    b=B[0]
    best=0
    for q in splits(k,b):
        ways=1
        for x in q:ways*=x+1
        charge(ways+1)
        total=sum(direct(z.count(0),B[1:]) for z in product(*(range(x+1) for x in q)))
        best=max(total,best)
    return best
@cache
def pred(k,B):
    if not k or not B:return 1
    a,r=divmod(B[0],k)
    E=[1]
    for x in [a+1]*r+[a]*(k-r):
        E.append(0)
        for j in reversed(range(1,len(E))):E[j]+=x*E[j-1]
    return sum(c*pred(k-j,B[1:]) for j,c in enumerate(E))
def sizes(q):
    if not q:yield ()
    for j in range(1,q+1):
        for a in sizes(q-j):yield (j,)+a
count=lossless=0
for k in range(1,5):
    for q in range(1,8):
        full=sum(comb(q,j) for j in range(k+1))
        best=q
        for B in sizes(q):
            charge(1)
            c=pred(k,B)
            assert c==direct(k,B)
            exact=k==1 or all(b<=2 or b+sum(B[:i])<=k for i,b in enumerate(B))
            assert exact==(c==full)
            count+=1
            lossless+=exact
            if exact:best=min(best,len(B))
        assert best==(1 if k==1 else 1+(max(0,q-k)+1)//2)
    print(k,7,pred(k,(7,)),pred(k,(3,2,2)),full,best)
print('compositions',count,lossless,'units with replay',2*units)
