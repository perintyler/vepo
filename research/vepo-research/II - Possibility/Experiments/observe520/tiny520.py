from proj520 import *
from random import Random
rng=Random(520)
def test(n,records):
    active=(1<<n)-1
    support,forced,S,wits=minimum(active,records,Work())
    valid=[]
    for t in range(active+1):
        ok=True
        for _,_,C,cols,F in records:
            seen={}
            for x in range(active+1):
                if not any(x&~m==a for a,m in C):continue
                costs=[sum(c for b,c in zip(cols,row) if not b or b&x) for row in F]
                mask=sum(1<<i for i,v in enumerate(costs) if v==min(costs))
                seen[x&t]=seen.get(x&t,mask)&mask
            if not all(seen.values()):ok=False;break
        if ok:valid.append(t)
    assert S in valid and S.bit_count()==min(map(int.bit_count,valid))
    assert forced==reduce(int.__and__,valid)
    return S.bit_count()
assert test(3,[(1,1,[(1,0),(2,0),(4,0)],[0,1,2,4],[[0,1,0,0],[0,0,1,0],[0,0,0,1]])])==1
assert test(3,[(1,1,[(0,7)],[0,4],[[0,1],[0,0]])])==0
for _ in range(300):
    n=rng.randint(1,6)
    rec=[]
    for j in range(rng.randint(1,3)):
        C=[(x,0) for x in range(1<<n) if rng.randrange(3)] or [(0,0)]
        F=[[rng.randint(-2,2) for _ in range(n+1)] for _ in range(rng.randint(2,4))]
        rec.append((j,1,C,[0,*bits((1<<n)-1)],F))
    test(n,rec)
print('300 exhaustive + triple + weak dominance')
