from itertools import combinations
from collections import Counter
# Prefix 1..5 uses u=2 q=2. Prefix 6 adds block 1..6, remaining 7..9 local q=1.
old=[(1,),(2,),(1,2,3),(4,),(4,5),(1,2,3,4,5,6),(7,),(7,8),(7,8,9)]
Q=[(0,),(0,1),(2,),(2,3),(2,4),(5,),(5,6),(5,7),(5,8)]
units=0
for A in combinations(range(1,10),5):
    units+=1
    B=tuple(i for i in range(1,10) if i not in A)
    R=old+[A,B+(10,),A+(11,),B+(10,12)]
    for i,idx in enumerate(Q+[(9,10),(10,11),(11,12)],1):
        assert sorted(v for k in idx for v in R[k])==list(range(1,i+1))
    degree=Counter(i for r in R for i in r)
    assert max(degree.values())==5 and max(map(len,R))==6
    # Try making colors of 7..9 be 4,5,6, with assignments to last three by complement.
    color={i:(i if i<=6 else i-3) for i in range(1,10)}
    L=[x for x in range(1,7) if x not in {color[i] for i in A}]
    P=[x for x in range(1,7) if x not in {color[i] for i in B}]
    if len(L)!=1 or len(P)!=2:continue
    color.update({10:P[0],11:L[0],12:P[1]})
    assert all(len(set(color[i] for i in r))==len(r) for r in R)
    print('records',R,'colors',color,'units',units)
    break
else:raise AssertionError
