from itertools import combinations,permutations
from collections import Counter
from fractions import Fraction as F
units=60000
assert units<=750000
def rank(A):
    piv={}
    for row in A:
        r={i:F(1) for i in row}
        while r:
            j=min(r)
            if j not in piv:
                piv[j]={i:x/r[j] for i,x in r.items()}
                break
            v=r[j]
            for i,x in piv[j].items():
                r[i]=r.get(i,0)-v*x
                if not r[i]:del r[i]
    return len(piv)

for n in [6]:
    m=(1<<n)-1
    es=list(combinations(range(n),2))
    known=set()
    hist=Counter()
    for g in [sum(1<<i for i,e in enumerate(es) if e not in [(0,1),(1,2),(3,4),(3,5),(4,5)])]:
        if g in known:continue
        edges=[e for i,e in enumerate(es) if g>>i&1]
        def parts(X):
            out=[]
            while X:
                y=X&-X
                while True:
                    z=y
                    for i,j in edges:
                        e=(1<<i)|(1<<j)
                        if y&e:y|=e&X
                    if y==z:break
                out.append(y)
                X^=y
            return out
        if len(parts(m))!=1:continue
        known.add(g)
        parts_table=[parts(m^B) for B in range(m+1)]
        C=[x for x in range(m+1) if len(parts_table[m^x])<=1]
        L=max(B.bit_count() for B,T in enumerate(parts_table) if len(T)==1
              and all(any(((1<<i)|(1<<j))&u and ((1<<i)|(1<<j))&T[0]
                          for i,j in edges) for u in [1<<v for v in range(n) if B>>v&1]))
        vc=max(S.bit_count() for S in range(m+1) if len({x&S for x in C})==1<<S.bit_count())
        A=[[0]+T for B,T in enumerate(parts_table) if B.bit_count()<=L]
        gap=len(C)-rank(A)
        assert L<=vc<=L+1
        assert not gap or vc==L+1
        assert (L,vc,gap)==(4,5,0)
        print('disconnected',sorted(set(range(m+1))-set(C)))
        hist[L,vc,gap]+=1
        if vc>L:print(n,g,edges,L,vc,gap)
    print(n,len(known),sorted(hist.items()))
print("units",units)
