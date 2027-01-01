from first import frontier
from random import Random
rng=Random(1219)
for s in [3,4]:
    for _ in range(20000):
        t=tuple(rng.randrange(3) for x in range(1<<s))
        if len(frontier(t))>1:
            print("ternary",s,t,frontier(t))
            break
    else: print("ternary",s,"none")
def tree(n,d):
    if d==0:return [rng.randrange(2)]*(1<<n)
    i=rng.randrange(n)
    l,r=tree(n-1,d-1),tree(n-1,d-1)
    return [(r if x>>i&1 else l)[(x&((1<<i)-1))|((x>>(i+1))<<i)] for x in range(1<<n)]
for d in [3,4]:
    for j in range(30000):
        t=tuple(tree(5,d))
        if len(frontier(t))>1:
            print("Boolean",d,j,t,frontier(t),sum(b<<k for k,b in enumerate(t)))
            break
    else: print("Boolean",d,"none")

