from math import comb
from itertools import combinations,product
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
def layer(R,q,j):
    for ii in combinations(range(R),j):
        for labels in product(range(1,q+1),repeat=j):
            d=dict(zip(ii,labels))
            yield tuple(d.get(k,0) for k in range(R))
def laminar(R,q,u):
    n=sum(comb(R,j)*q**j for j in range(min(R,u)+1))
    charge(n*(4*R+q*R+2))
    words=[x for j in range(min(R,u)+1) for x in layer(R,q,j)]
    assert n==len(words)==len(set(words))
    records={}
    for i,w in enumerate(words):
        for k,t in enumerate(w):
            if t:records.setdefault(w[:k+1],set()).add(i)
        assert len(records)==i
    assert max((sum(t!=0 for t in w) for w in words))<=u
    for i in range(n):
        path=()
        for _ in range(R):
            positive=[t for t in range(1,q+1) if i in records.get(path+(t,),())]
            assert len(positive)<=1
            path+=(positive[0] if positive else 0,)
        assert words[i]==path
    return n
def flat(R,q,u):
    n=sum(comb(R*q,j) for j in range(min(u,R*q)+1))
    charge(n*(R*q+1))
    words=[ii for j in range(min(u,R*q)+1) for ii in combinations(range(R*q),j)]
    assert len(set(words))==n
    return n
for R,q,u in product(range(5),range(5),range(4)):
    a,b=laminar(R,q,u),flat(R,q,u)
    assert a<=b
    if R==q==4:print(R,q,u,a,b)
for R,q,u in ((5,3,5),(3,5,3),(2,10,2)):
    n=laminar(R,q,u)
    print(R,q,u,n,n-1)
print('with replay',2*units)
