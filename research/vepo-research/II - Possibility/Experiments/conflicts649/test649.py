from random import Random
from search649 import *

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
        seen=defaultdict(set)
        for y in ys:
            if labels[x]!=labels[y]:continue
            flip=chunks[x]^chunks[y]
            seen[(sum(a!=b for a,b in zip(x,y)),len({K[i][0] for i in flip}),sum(K[i][2] for i in flip))].add(frozenset(i for i in range(1,n+1) if x[i-1]!=y[i-1]))
        yield dict(enumerate(x,1)),{s:seen[s] for s in seen if not any(z!=s and all(a<=b for a,b in zip(z,s)) for z in seen)}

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

def run(compiler,mode):
    c=Counter()
    def check(n,args,i):
        w=Work()
        plan=compiler(*args,w)
        for x,answers in exhaustive(n,*args):
            got=all_masks(*args,plan,x)
            assert got==answers,(mode,i,args,x,answers,got)
            c['queries']+=1
            c['unrepairable']+=int(not answers)
            c['ties']+=int(any(len(A)>1 for A in got.values()))
            c['trade']+=int(len(answers)>1)
            c['masks']+=sum(map(len,answers.values()))
        c['retained']+=sum(map(len,plan.values()))
        c['max']=max([c['max']]+[len(A) for A in plan.values()])
        return plan
    print(mode,check(2,([],[(1,)],{},[(0,(1,-2),1)]),'activation'))
    print(mode,check(2,([],[(1,2)],{},[]),'tie'))
    c.clear()
    for i,args in enumerate(cases(5,1200)):check(5,args,i)
    print(mode,c)
    for n in [3,6,8]:
        w=Work()
        try:
            plan=compiler([],[(i,-i-n) for i in range(1,n+1)],{},[],w)
            print(mode,n,len(plan),sum(map(len,plan.values())),max(map(len,plan.values())),dict(w))
        except OverflowError as e:print(mode,n,'unknown',str(e),dict(w))
if __name__=='__main__':
    for both in (True,False):
        run(lambda *args:cover(*args,both=both),both)
