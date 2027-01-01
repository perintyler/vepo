from itertools import permutations
from random import Random
rng=Random(290)
cost=0
def tick(n=1):
    global cost
    assert cost+n<=1000000
    cost+=n
def table(d,h,limit):
    start=cost
    perms=list(permutations(range(d))) # positions indexed by action
    P=perms[0]
    ids=range(d)
    def mask(f):
        return sum(1<<(d*i+j) for i in ids for j in ids if f(i,j))
    chain=mask(lambda i,j:i==j)
    def cross(X,Y):
        tick()
        return mask(lambda i,j:Y[j]-X[i]<=h)
    inner={X:mask(lambda i,j:X[i]<X[j]) for X in perms}
    pp=cross(P,P)
    cases=[]
    for Q in perms[1:]:
        QQ=cross(Q,Q)
        if QQ&pp&~cross(P,Q)==0:continue
        common=[k for k in range(1,d) if max(Q[:k])<k]
        if common:cases.append((Q,QQ,common))
    if d>=6:rng.shuffle(cases)
    cache={}
    def step(X,Y):
        if (X,Y) not in cache:cache[X,Y]=cross(X,Y)
        return cache[X,Y]
    for Q,qq,common in cases:
        pool=perms.copy()
        if d>=6:rng.shuffle(pool)
        for R in pool:
            tick()
            if cost-start>limit:
                print('guard',d,h,cost,flush=True);return False
            E=pp&qq&step(P,R)&step(R,Q)
            if chain&~E or not E&~step(P,Q):continue
            J=inner[P]&inner[Q]&inner[R]
            for k in common:
                if max(R[:k])<k:continue
                W=[X for X in perms if max(X[:k])<k and not J&~inner[X]]
                seen={P}
                todo=[P]
                while todo and Q not in seen:
                    X=todo.pop()
                    for Y in W:
                        if Y not in seen and not E&~step(X,Y):
                            seen.add(Y)
                            todo.append(Y)
                if Q not in seen:
                    print('found',d,h,k,P,Q,R,len(W),len(seen),E,J,cost)
                    return True
    print('all',d,h,cost,flush=True)
for d,h,limit in [(3,1,5000),(4,1,20000),(4,2,20000),(5,1,100000),(5,2,100000),(5,3,100000),(6,2,200000),(6,1,200000),(6,3,200000)]:
    if table(d,h,limit):break
