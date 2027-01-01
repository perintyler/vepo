from search import choices
from random import Random
rng=Random(1219)
def make(rest,pts,d):
    if not d:
        if rng.randrange(3):return []
        i,j=rng.sample(rest,2)
        a,b=rng.randrange(2),rng.randrange(2)
        return [x for x in pts if x>>i&1==a and x>>j&1==b]
    i=rng.choice(rest)
    return sum([make([j for j in rest if j!=i],[x for x in pts if x>>i&1==a],d-1) for a in range(2)],[])
for k in range(30000):
    pts=tuple(sorted(make(list(range(6)),range(64),3)))
    f=choices(6,pts)
    if len(f)>1:
        print(k,pts,f)
        break
    if k%5000==4999:
        print(k,choices.cache_info(),flush=True)
        choices.cache_clear()
