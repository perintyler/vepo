from itertools import permutations
from random import Random
rng=Random(290)
cost=0
def tick(n=1):
    global cost
    assert cost+n<=600000
    cost+=n
def table(d,h,limit):
    start=cost
    perms=list(permutations(range(d)))
    P=perms[0]
    ids=range(d)
    def mask(f):
        return sum(1<<(d*i+j) for i in ids for j in ids if f(i,j))
    chain=mask(lambda i,j:i==j)
    def cross(X,Y):return mask(lambda i,j:-d<Y[j]-X[i]<=h)
    def inner(X):return mask(lambda i,j:0<X[j]-X[i]<=h+d)
    J0={X:inner(X) for X in perms}
    pp=cross(P,P)
    cases=[]
    for Q in perms[1:]:
        QQ=cross(Q,Q)
        if QQ&pp&~cross(P,Q)==0:continue
        cases.append((Q,QQ))
    if not cases:return
    cache={}
    def step(X,Y):
        if (X,Y) not in cache:
            tick()
            cache[X,Y]=cross(X,Y)
        return cache[X,Y]
    trial=0
    while cost-start<limit:
        tick()
        Q,qq=rng.choice(cases)
        X,Y=rng.choices([P,Q],k=2) if trial%3 else rng.choices(perms,k=2)
        trial+=1
        cut=rng.randint(1,d-1)
        # Swap the final part of the first block with the start of the next.
        a,b=rng.randint(1,d-cut),rng.randint(1,cut)
        z=list(range(2*d))
        z[d-a:d+b]=rng.sample(z[d-a:d+b],a+b)
        if min(z[d:])>=d:continue
        R=tuple(z[i] for i in X)
        S=tuple(z[d+i]-d for i in Y)
        E=pp&qq&cross(P,R)&cross(R,S)&cross(S,Q)
        if chain&~E or not E&~step(P,Q):continue
        J=J0[P]&J0[Q]&inner(R)&inner(S)
        W=[X for X in perms if not J&~J0[X]]
        seen={P}
        todo=[P]
        while todo and Q not in seen:
            X=todo.pop()
            for Y in W:
                if Y not in seen and not E&~step(X,Y):
                    seen.add(Y)
                    todo.append(Y)
        if Q not in seen:
            print('found',d,h,P,Q,R,S,len(W),len(seen),E,J,cost)
            return True
    print('cap',d,h,cost,flush=True)
for d,h,limit in [(3,1,5000),(4,1,45000),(4,2,45000),(5,1,90000),(5,2,90000),(6,2,120000),(6,1,120000)]:
    if table(d,h,limit):break
