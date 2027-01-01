from itertools import combinations,product
from fractions import Fraction
from collections import Counter
from math import comb
cost=0
def tick():
    global cost
    assert cost<650000
    cost+=1
names=tuple(range(1,16))
def ok(a,b,c,d):
    return c not in (a,b,a^b) and d not in (a,b,c,a^b,a^c,b^c,a^b^c)

def literal(S,T):
    val=0
    for rows in product(S,S,T,T):
        tick()
        val+=len({tuple((r&x).bit_count()%2 for r in rows) for x in range(16)})==16
    return Fraction(val,(len(S)*len(T))**2)

def orbit(seed):
    left=[seed]
    seen={seed}
    for s in left:
        tick()
        for i in range(4):
            for j in range(4):
                if i==j:continue
                t=tuple(sorted(x^(1<<j if x>>i&1 else 0) for x in s))
                if t not in seen:
                    seen.add(t);left.append(t)
    return seen

def search():
    best=Fraction(0)
    wins=[]
    total=0
    reps=Counter()
    for size in range(2,8):
        seen=set()
        for S in combinations(names,size):
            if S in seen:continue
            group=orbit(S)
            reps[size]+=1
            seen.update(group)
            available=sorted(set(names)-set(S))
            weights={(c,d):sum(ok(a,b,c,d) for a,b in combinations(S,2)) for c,d in combinations(available,2)}
            for n in range(size,len(available)+1):
                for T in combinations(available,n):
                    tick()
                    total+=len(group)*(1 if n==size else 2)
                    top=4*sum(weights[x] for x in combinations(T,2))
                    if top*best.denominator>=best.numerator*(size*n)**2:
                        val=Fraction(top,(size*n)**2)
                        if val>best:best=val;wins=[]
                        wins.append((S,T))
        assert len(seen)==comb(15,size)
    assert total==sum(comb(15,a)*comb(15-a,b) for a in range(2,14) for b in range(2,16-a))
    print('reps',reps,total,cost)
    print('best',best,len(wins),wins[:3])
    for S,T in wins[:4]:assert literal(S,T)==best
    return best
for S,T in [((1,2,3),(4,8,12)),((1,2,4,8),(14,13,11,7))]:
    print(S,T,literal(S,T))
search()
print(cost)
