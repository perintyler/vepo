from itertools import permutations, combinations
from collections import Counter
from math import comb
left=150000
def pay(n=1):
    global left
    assert n<=left
    left-=n
def signature(p):
    pay(1)
    return sum(1<<(x*6+y) for x,y in combinations(p,2) if x>y)
for n in range(2,5):
    for a,b in [(1,4),(1,3),(2,5),(1,2)]:
        full=[p for p in permutations(range(n)) if signature(p).bit_count()*b<=a*(n+1)]
        constraints=[]
        for k in range(2,n):
            for s in combinations(range(n),k):
                words=[signature([i for i in p if i in s]) for p in full]
                candidates=[]
                for q in permutations(s):
                    e=signature(q)
                    pay(len(words))
                    candidates.append(sum(1<<j for j,z in enumerate(words) if (z^e).bit_count()*b<=(k+1)*a))
                constraints.append(candidates)
        top=0
        for family in range(1<<len(full)):
            pay()
            if family.bit_count()<=top:continue
            pay(sum(map(len,constraints)))
            if all(any(family&z==family for z in choices) for choices in constraints):
                top=family.bit_count()
        print('adaptive maximum',n,a,b,top)
# Cover the orientation vectors on a fixed matching of adjacent positions.
def center(x,m):
    pay(m+1)
    v=0
    for i in range(m):
        if x>>i&1:v^=i+1
    return x^(1<<(v-1)) if v else x
for t,m in ((1,1),(1,3),(1,7),(2,3),(3,3)):
    groups=Counter()
    for v in range(1<<(t*m)):
        w=sum(center((v>>(j*m))% (1<<m),m)<<(j*m) for j in range(t))
        assert (v^w).bit_count()<=t
        groups[w]+=1
    assert set(groups.values())=={(m+1)**t}
    print('stars',t,m,len(groups),(m+1)**t)
print('charged',150000-left)

