from attack import *
import random,math,itertools
rng=random.Random(7401)
w=Counter()
for _ in range(100):
    n=rng.randint(2,4)
    keys=[(rng.randrange(n),rng.randint(1,3)) for _ in range(rng.randint(2,7))]
    rows=[[(c,1,sum(k==i and p<=c for k,p in keys)) for c in range(4)] for i in range(n)]
    attacks=[tuple(sorted(rng.choices(range(n),k=2))) for _ in range(rng.randint(1,4))]
    Q=rng.randrange(6)
    E=rng.randrange(5)
    V=rng.randrange(1,14)
    vals=list(itertools.product(range(4),repeat=n))
    def good(batch):
        for s in attacks:
            ok=set(batch)
            for i in s:
                d=min((d for k,d in keys if k==i),default=0)
                k=next((j for j in ok if keys[j]==(i,d)),None)
                if k is not None:ok.remove(k)
            for z in vals:
                if sum(z)>E:continue
                limit(w,'brute',1,3000000)
                if math.prod(1+sum(keys[j][0]==i and keys[j][1]<=c for j in ok) for i,c in enumerate(z))>=V:break
            else:return False
        return True
    possible=any(good(b) for b in combinations(range(len(keys)),min(Q,len(keys))))
    assert possible==(setup(rows,E,Q,V,w)(attacks) is not None)
print(w)
