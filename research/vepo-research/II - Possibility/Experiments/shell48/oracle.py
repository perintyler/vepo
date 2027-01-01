from count import *
from test_synthesis import legal
from graphs import generate
from math import comb
from line_edits import compile_family
import random
rng=random.Random(4801)
tot=0
for k in range(120):
    n=k%7+2
    rules=[]
    for _ in range(rng.randrange(n*2)):
        a,b,*tail=rng.sample(range(1,n+1),min(n,rng.choice([2,3])))
        rules.append(tuple(sorted([-a,b]+[x*rng.choice([-1,1]) for x in tail])))
    rep,dag,members,simple=reduce(n,rules,Counter())
    terms=Counter()
    raw=[(rng.sample(range(1,n+1),rng.randrange(min(n,3)+1)),rng.randrange(-50,51)) for _ in range(n+1)]
    for vs,x in raw:
        r=set(rep[v] for v in vs)
        terms[sum(idx(v) for v in r if not any(v in dag[u] for u in r))]+=x
    seq,_=order(members,list(terms)+list(map(scope,simple)))
    z=Solver().solve(members,simple,terms,seq)
    vals=defaultdict(set)
    tot+=1<<n
    assert tot<=30000
    for x in range(1<<n):
        if legal(x,rules): vals[sum(c for vs,c in raw if all(x&idx(v) for v in vs))].add(x)
    assert z.all==sum(map(len,vals.values()))
    assert z.poly=={i:len(u) for i,u in vals.items() if i<=min(vals)+32}
    for i in z.poly:
        assert {read(z,i,j) for j in range(z.poly[i])}==vals[i]
print('tiny',tot)
for t in (1,2,3,4):
    a,b,z=generate([(3*j+i,3*j+(i+1)%3) for i in range(3) for j in range(t)])
    solver=Solver()
    ans=solver.solve(*prepare(compile_family(a,b),z))
    assert ans.poly=={11*t+4*j:comb(t,j)*6**(t-j)*2**j for j in range(t+1)}
    print('triangles',t,ans.poly,solver.work)
