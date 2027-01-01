from fractions import Fraction as F
from itertools import product
from collections import Counter
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
def merged(X):
    M=Counter()
    for x in X:M[tuple(F(t,x[0]) for t in x)]+=x[0]
    return M
for d in range(3,9):
    charge(2**d*(d+1))
    P=[[],[]]
    for x in product((1,2),repeat=d):P[sum(v==1 for v in x)%2].append(x)
    for i in range(d):
        A,B=[merged([x[:i]+x[i+1:] for x in row]) for row in P]
        assert A==B
    A,B=map(merged,P)
    N=sum(A[x]!=B[x] for x in A.keys()|B.keys())
    assert N==2**d-1
    print(d,len(A),len(B),N)
for k in range(2,5):
    V=list(product(range(-1,2),repeat=k))
    charge((k+1)*len(V)**2)
    rows={}
    for j,x in enumerate(V):
        for i in range(k):
            rows.setdefault((i,x[:i]+x[i+1:]),{})[j]=F(1)
        rows.setdefault((k,tuple(y-x[0] for y in x)),{})[j]=F(2)**x[0]
    basis={}
    for row in rows.values():
        while row:
            i=min(row)
            if i not in basis:
                basis[i]={u:v/row[i] for u,v in row.items()}
                break
            a=row[i]
            for u,v in basis[i].items():
                row[u]=row.get(u,0)-a*v
                if not row[u]:del row[u]
    print('rank',k,len(V),len(basis))
    assert len(basis)==len(V)-1
print('units with replay',units*2)
