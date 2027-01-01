from fractions import Fraction as Q
from itertools import product
from math import ceil
from random import Random

def rref(rows):
    basis={}
    for row in rows:
        x=list(map(Q,row))
        for i in sorted(basis):
            if x[i]:
                x=[a-x[i]*b for a,b in zip(x,basis[i])]
        k=next((i for i,a in enumerate(x) if a),None)
        if k is None: continue
        x=[a/x[k] for a in x]
        for i,r in basis.items():
            if r[k]: basis[i]=[a-r[k]*b for a,b in zip(r,x)]
        basis[k]=x
    return basis
def kernel(rows,n):
    b=rref(rows)
    return [[Q(int(i==j)) if i not in b else -b[i][j] for i in range(n)]
            for j in range(n) if j not in b]
def rank(rows): return len(rref(rows))

rng=Random(67)
cases=0
mixed=0
tested=0
tight=0
for n,d in product(range(2,6),(2,3)):
    D=n*d
    totals=[[int(i//n==j) for i in range(D)] for j in range(d)]
    for _ in range(15):
        rows=totals[:]
        for j in range(rng.randrange(8)):
            group=rng.randrange(d+2)
            rows.append([rng.randint(-2,2) if group>=d or group==i//n else 0 for i in range(D)])
        null=kernel(rows,D)
        total=0
        pure=0
        for j in range(d):
            projected=[x[j*n:(j+1)*n] for x in null]
            U=kernel(projected,n)
            a=len(U)
            pure+=a
            threshold=ceil(n/a)-1
            E=[[int(i==k) for k in range(n)] for i in range(n)]
            forbid=[]
            jobs=[]
            for code in range(1<<n):
                active=[i for i in range(n) if code>>i&1]
                increment=rank(U+[E[i] for i in active])-a
                supported=kernel(projected+[E[i] for i in range(n) if i not in active],n)
                if increment<threshold: forbid.extend(supported)
                jobs.append((increment,supported))
                tested+=1
            witnesses=kernel(forbid,n)
            y=next(v for v in witnesses if sum(v))
            y=[x/sum(y) for x in y]
            needed=min(cost for cost,forms in jobs if any(sum(a*b for a,b in zip(y,f)) for f in forms))
            assert needed>=threshold
            total+=a-1+needed
        assert pure<=rank(rows)
        mixed+=pure<rank(rows)
        lower=d*min(x+ceil(n/x)-2 for x in range(1,n+1))
        assert total>=lower
        tight+=total==lower
        cases+=1
print("first batches",cases,"mixed",mixed,"subsets",tested,"equal",tight)
