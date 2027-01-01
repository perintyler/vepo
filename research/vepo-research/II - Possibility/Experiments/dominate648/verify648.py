from random import Random
from fixed648 import *

def exhaustive(n,F,G,D,K):
    def lit(x,t):
        return (abs(t)==TRUE or x[abs(t)-1])==(t>0)
    def sat(x,rows):return all(any(lit(x,t) for t in row) for row in rows)
    def on(x,row):return all(lit(x,t) for t in row)
    xs=[x for x in product([False,True],repeat=n) if sat(x,F)]
    ys=[y for y in xs if sat(y,G)]
    labels={x:tuple(on(x,r) for r in D.values()) for x in xs}
    chunks={x:{i for i,(p,r,b) in enumerate(K) if on(x,r)} for x in xs}
    for x in xs:
        seen=set()
        for y in ys:
            if labels[x]!=labels[y]:continue
            flip=chunks[x]^chunks[y]
            seen.add((sum(a!=b for a,b in zip(x,y)),len({K[i][0] for i in flip}),sum(K[i][2] for i in flip)))
        yield dict(enumerate(x,1)),{s for s in seen if not any(z!=s and all(a<=b for a,b in zip(z,s)) for z in seen)}

def cases(n,count):
    rng=Random(648)
    def row(k):return tuple(rng.choice([-1,1])*i for i in rng.sample(range(1,n+1),k))
    def pair():return row(2) if rng.getrandbits(1) else (TRUE,)+row(1)
    for _ in range(count):
        F=[row(rng.randint(1,3)) for j in range(rng.randrange(6))]
        G=[row(rng.randint(1,3)) for j in range(1+rng.randrange(3))]
        D={i:pair() for i in range(rng.randrange(4))}
        K=[(rng.randrange(3),pair(),rng.randint(1,7)) for i in range(1+rng.randrange(7))]
        yield F,G,D,K
if __name__=='__main__':
    C=Counter()
    control=([],[(1,)],{},[(0,(1,-2),1)])
    assert next(exhaustive(2,*control))[1]=={(1,1,1),(2,0,0)}
    try:compile_all(*control,Work())
    except Unknown as e:print('control declined',e)
    else:raise AssertionError
    for i,args in enumerate(cases(5,1200)):
        oracle=list(exhaustive(5,*args))
        cat='empty' if not oracle else 'total' if all(opt for x,opt in oracle) else 'partial'
        C[cat]+=1
        try:plan=compile_all(*args,Work())
        except Unknown as e:
            C['declined',cat]+=1
            C['reason',e.args[0][0]]+=1
            continue
        C['cert',cat]+=1
        for x,opt in oracle:
            result=query(*args,plan,x)
            assert set(result)==opt,(args,x,opt,result)
            C['queries']+=1
            C['width',len(opt)]+=1
    print(C)
