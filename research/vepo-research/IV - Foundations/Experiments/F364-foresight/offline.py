from itertools import product
from math import prod
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
def paths(p):
    A=[]
    for i in range(1,len(p)):
        a=[]
        while i:
            if i in a:return None
            a.append(i)
            i=p[i]
        A.append(a)
    return A
def valid(old,new,H,D):
    for t in range(1,D+1):
        opts=[]
        for i,j,s in zip(old[1:],new[1:],H):
            if s:
                opts.append((i,j) if t==s else ((i,) if t<s else (j,)))
            else:
                opts.append((i,0) if t==1 else ((0,j) if t==D else (0,)))
        if not all(paths((0,)+z) for z in product(*opts)):return False
    return True

for n in range(2,5):
    count=positive=0
    for row in product(*(range(i) for i in range(1,n+1))):
        old=(0,)+row
        A=paths(old)
        for D in range(2,n+1):
            charge((D+1)**n+1)
            taken=set()
            F={}
            for p in sorted(A,key=len,reverse=True):
                if len(p)<=D or set(p[1:D])&taken:continue
                taken.update(p[1:D])
                for j in range(1,D):F[p[j]]=p[j-1]
            def preorder(i):
                order=[i]
                for j in sorted(range(1,n+1),key=lambda j:j!=F.get(i)):
                    if old[j]==i:order+=preorder(j)
                return order
            P=preorder(0)[1:]
            new=(0,)+tuple((P+[0])[P.index(i)+1] for i in range(1,n+1))
            best=min(H.count(0) for H in product(range(D+1),repeat=n) if valid(old,new,H,D))
            assert best==len(taken)//(D-1)
            count+=1
            positive+=best>0
    print('preorder',n,count,positive)

old=(0,0,1,2,2,3,4)
charge(7**6+7**5)
freq={None:0,3:0,4:0}
for row in product(range(7),repeat=6):
    new=(0,)+row
    A=paths(new)
    if A is None:continue
    x=next((v for v in A[1] if v in (3,4)),None)
    freq[x]+=1
    H=(3,2,0 if x==3 else 2,0 if x==4 else 2,1,1)
    assert valid(old,new,H,3)
print('arm choices',freq)
assert sum(freq.values())==7**5
print('units with replay',2*units)
