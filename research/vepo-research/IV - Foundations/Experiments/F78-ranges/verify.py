from itertools import combinations
from fractions import Fraction
from random import Random
charged=0
def charge(n=1):
    global charged
    assert charged+n<=125000
    charged+=n

def rank(V):
    charge()
    piv={}
    for v in V:
        while v:
            i=v.bit_length()
            if i not in piv:
                piv[i]=v
                break
            v^=piv[i]
    return len(piv)
def contrasts(rows,S):
    base={}
    out=[]
    for i in S:
        for c,x in rows[i].items():
            out.append(x^base.setdefault(c,x))
    return out

def family(n,b):
    for k in range(1,b+1):
        for t in combinations(range(n),k):
            charge()
            yield t

def select(rows,k,b):
    menu={P:contrasts(rows,P) for P in family(len(rows),b) if len(P)>1}
    jobs=set()
    used=0
    V=[]
    r=0
    while menu:
        best=max(menu,key=lambda P:Fraction(rank(V+menu[P])-r,len(P)))
        if used+len(best)>k:break
        V+=menu.pop(best)
        jobs.update(best)
        used+=len(best)
        old=r
        r=rank(V)
        if old==r:break
    actual=rank(contrasts(rows,jobs))
    assert r<=actual and len(jobs)<=k
    return actual

rng=Random(78)
# Compute the product bound directly using actual costs via a conservative
# linear lower bound on 1-exp(-x) from the alternating series to order 6.
def lower(x):
    val=0
    for j in range(6,0,-1):
        val=x*(1-val)/j
    return val
worst=Fraction(1)
cases=0
for n in [6,7,8]:
    for _ in range(8):
        rows=[{} for _ in range(n)]
        for c in range(6):
            a,b=sorted(rng.sample(range(n),2))
            for i in range(a,b+1): rows[i][c]=rng.randrange(1<<12)
        values={}
        for S in family(n,n):
            r=values[S]=rank(contrasts(rows,S))
            for B in (2,3):
                parts=[S[i:i+B] for i in range(0,len(S)-1,B-1)]
                V=[v for T in parts for v in contrasts(rows,T)]
                assert rank(V)==r
        for B in (2,3):
            for k in (4,n-1):
                opt=max(v for S,v in values.items() if len(S)==k)
                obtained=select(rows,k,B)
                L=k-1+(k-2)//(B-1)+1
                x=Fraction(k-B,L)
                assert obtained>=opt*lower(x)
                if opt:worst=min(worst,Fraction(obtained,opt))
                cases+=1
print("interval",cases,worst,charged,flush=True)

for n in range(3,9):
    rows=[{} for _ in range(n)]
    edges=[e for e in combinations(range(n),2) if rng.randrange(2)]
    for c,(i,j) in enumerate(edges):
        rows[i][c]=0
        rows[j][c]=1<<c
    for S in family(n,n):
        assert rank(contrasts(rows,S))==sum(i in S and j in S for i,j in edges)
    sets=[{i for i in range(10) if rng.randrange(2)} for j in range(n)]
    rows=[{(i,e):(1<<e if j==i else 0) for i,A in enumerate(sets) for e in A} for j in range(n)]
    for S in family(n,n):
        if len(S)>=2:
            assert rank(contrasts(rows,S))==len(set.union(*(sets[i] for i in S)))
print("reductions",charged,flush=True)
# Check all co-occurrence graphs and nonsingleton supports on four vertices.
pairs=list(combinations(range(4),2))
for m in range(1<<len(pairs)):
    E=[e for j,e in enumerate(pairs) if m>>j&1]
    for R in family(4,4):
        rows=[{0:1<<i} if i in R else {} for i in range(4)]
        reached={R[0]}
        for _ in R:
            for e in E:
                if reached.intersection(e) and set(e)<=set(R):reached.update(e)
        assert (reached==set(R))==(rank([v for e in E for v in contrasts(rows,e)])==len(R)-1)
print("supports",charged)

