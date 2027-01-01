"""Exhaustive tiny menu forecasts, exact occupancy and one-query digit recovery."""
from collections import Counter
from fractions import Fraction as F
from itertools import product, combinations
from math import comb, factorial
from random import Random
from diversity import Menus

if not __debug__:raise RuntimeError
counts=Counter(reserve=18000)
def tick(key,n=1):
    if counts.total()+n>190000:raise RuntimeError("aggregate")
    counts[key]+=n

def avg(masses,b):
    return sum(1-(1-F(m,sum(masses)))**b for m in masses)

def oracle(sites,L):
    tick("case")
    c=Menus(sites,L)
    raw=[]
    for seq in product(*(range(len(menu)) for menu in sites)):
        tick("choice")
        text=b"".join(menu[i] for i,menu in zip(seq,sites))
        if len(text)==L:
            raw.append((seq,text))
    assert c.total==len(raw)
    tick("rank",c.total)
    assert [c.unrank(i) for i in range(c.total)]==raw
    masses=Counter(text for _,text in raw)
    for word,m in masses.items():
        tick("mult")
        assert c.multiplicity(word)==m
    if not c.total:return
    for b in (2,3):
        tick("tuple",c.total**b)
        full=F(sum(len({x[1] for x in take}) for take in product(raw,repeat=b)),c.total**b)
        assert avg(list(masses.values()),b)==full
        # Mean over uniform occurrences of the implementation's integer score.
        num=sum((c.total**b-(c.total-masses[t])**b)//masses[t] for _,t in raw)
        assert F(num,c.total**b)==full

catalog=[(b"",b"a"),(b"b",b"ab"),(b"a",b"a"),(b"b",b""),(b"ba",b"a")]
for sites in product(catalog,repeat=3):
    for length in range(7):
        oracle(sites,length)
print("tiny",counts,counts.total(),flush=True)
for pair in ((3,3),(4,1,1)):
    print(pair,"collision",sum(m*m for m in pair),avg(pair,2),avg(pair,3))
for j,masses in enumerate(([1]*32,[16]*2,[24]+[1]*8,[32])):
    d=Menus([[bytes([i]) for i,m in enumerate(masses) for _ in range(m)]],1)
    truth=avg(masses,32)
    ans=d.forecast(32,Random(41+j).randrange,precision=2,confidence_bits=3,max_samples=5000)
    tick("sample",ans.samples)
    assert ans.expected_texts is not None
    print("trial",j,ans.samples,round(float(ans.expected_texts),6),round(float(truth),6))

for orig,k in ((3,2),(3,3),(4,3)):
    n=orig*k
    B=n+1
    shifts=[(2*n*i*i+i)*B for i in range(n)]
    R=shifts[-1]
    D=R+B+factorial(k).bit_length()+1
    assert len({shifts[a]-shifts[b] for b,a in combinations(range(n),2)})==comb(n,2)
    edges=list(combinations(range(orig),2))
    for bits in range(1<<len(edges)):
        graph={e for i,e in enumerate(edges) if bits>>i&1}
        want=sum(set(combinations(C,2))<=graph for C in combinations(range(orig),k))
        tick("subsets",comb(orig,k))
        A=[0]*(k+1)
        for size in range(1,k+1):
            for C in combinations(range(n),size):
                tick("subsets")
                if all(i//orig!=j//orig and tuple(sorted((i%orig,j%orig))) in graph for i,j in combinations(C,2)):
                    A[size]+=1<<((k-size)*D+R-shifts[C[-1]]+shifts[C[0]])
        # Set P=kD+R after removing a common power. Reconstruct exact mass counts.
        exact=A[:]
        for j in range(k,0,-1):
            exact[j]-=sum(comb(u,j)*exact[u] for u in range(j+1,k+1))
            assert exact[j]>=0
        T=A[1]
        for factor,Z in ((1,sum(exact)),(factorial(k),sum(x*(T**k-(T-m)**k) for m,x in enumerate(exact)))):
            residue=(-1)**(k+1)*Z%(1<<D)
            assert residue%factor==0
            v=residue//factor
            got=0
            while v:
                tick("digit")
                got+=v% (1<<B)
                v>>=B
            assert got==factorial(k)*want
    print("digits",orig,k,1<<len(edges))
print(counts,counts.total())

