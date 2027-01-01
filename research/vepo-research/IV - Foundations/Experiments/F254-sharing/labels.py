from collections import Counter
from itertools import product,combinations
from random import Random
from math import prod
rng=Random(254)
count=0
def tick():
    global count
    assert count<500000
    count+=1

def values(m,s):
    return [((x&s).bit_count()^(s//m))&1 for x in range(m)]
def pairs(rows):
    mask=(1<<len(rows))-1
    nums=Counter()
    for c in zip(*rows):
        i=sum(x<<j for j,x in enumerate(c))
        nums[min(i,i^mask)]+=1
    return sum(v*(v-1)//2 for v in nums.values())
def theory(d,r):
    return prod(1-2**(i-r+1) for i in range(d))
for d in range(2,6):
    m=1<<d
    table=[values(m,s) for s in range(2*m)]
    for triple in combinations(range(m),3):
        tick()
        assert set(Counter(tuple(row[x] for x in triple) for row in table).values())=={m//4}
    assert len({sum(row[:4])%2 for row in table})==1
    if d<=3:
        for r in (d+1,d+2):
            hist=Counter()
            for seq in product(range(m),repeat=r):
                tick()
                hist[pairs([table[s] for s in seq])]+=1
            assert hist[0]==theory(d,r)*m**r
            assert sum(k*v for k,v in hist.items())==m**r*m*(m-1)*2**(-r)
            print('exact',d,r,sorted(hist.items()))
for d in (5,7):
    m=1<<d
    for r in (d+1,d+3,2*d):
        hist=[Counter() for _ in range(3)]
        for j in range(2000):
            tick()
            rows=[values(m,rng.randrange(2*m)) for _ in range(r)]
            hist[0][pairs(rows)]+=1
            weights=list(map(sum,rows))
            for row in rows:rng.shuffle(row)
            assert list(map(sum,rows))==weights
            hist[1][pairs(rows)]+=1
            hist[2][pairs([[rng.getrandbits(1) for x in range(m)] for _ in range(r)])]+=1
        print('sample',m,r,round(theory(d,r),4),m*(m-1)*2**(-r),
              [(h[0],round(sum(k*v for k,v in h.items())/2000,3)) for h in hist])
print('checks',count)
