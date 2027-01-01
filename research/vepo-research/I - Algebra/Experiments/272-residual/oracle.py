from itertools import product,combinations
from random import Random
from residual import compile_routes,TooWide
from stagger import factor
from collections import Counter
rng=Random(272)
probes=cases=paths=0
def check(m):
    global probes,cases,paths
    cases+=1
    automaton=compile_routes(m,m,6)
    probes+=automaton.probes
    assert probes<=2000000 and cases<=2000
    walks={0:[(0,)]}
    for a,b in sorted(m):
        walks.setdefault(b,[]).extend(p+(b,) for p in walks[a])
    allpaths=walks[max(walks)]
    paths+=len(allpaths)
    def score(p):
        x=Counter(i for e in zip(p,p[1:]) for i in range(4) if m[e]>>i&1)
        return sum(n*(n-1)//2 for n in x.values())
    tolls={e:rng.randint(-4,4) for e in m}
    assert all(automaton.value(p)==score(p) for p in allpaths)
    assert automaton.best(tolls)==min((score(p)+sum(tolls[e] for e in zip(p,p[1:])),p) for p in allpaths)
    for v,ps in walks.items():
        qs=sorted({p[p.index(v)+1:] for p in allpaths if v in p})
        rows=[tuple(score(p+q) for q in qs) for p in ps]
        def spans(group):
            for x in rows:
                offsets=[max(a-b for a,b in zip(x,y)) for y in group]
                if any(min(c+y[k] for c,y in zip(offsets,group))!=a for k,a in enumerate(x)):
                    return False
            return True
        width=next(k for k in range(1,len(ps)+1) if any(spans(g) for g in combinations(rows,k)))
        assert len(automaton.states[v])==width
        try:
            factor(rows)
        except ValueError:
            assert width>2
        else:
            assert width<=2
for z in product(range(4),repeat=4):
    check({(0,1):z[0],(0,2):z[1],(1,3):0,(2,3):0,(3,4):z[2],(3,5):z[3],(4,6):0,(5,6):0})
for _ in range(256):
    check({(a,b):rng.randrange(16) for b in range(1,7) for a in range(b) if b==a+1 or rng.random()<.4})
print(cases,paths,probes)
for n in (6,50):
    m={}
    for i in range(n):
        u=3*i
        m.update({(u,u+1):1,(u,u+2):0,(u+1,u+3):0,(u+2,u+3):0})
    try:
        automaton=compile_routes(m,m,6)
    except TooWide as err:
        print(n,err.args)
    else:
        print(n,max(map(len,automaton.states.values())),automaton.best()[0])
m={e:w<<(e[0]//6) for e,w in m.items()}
machine=compile_routes(m,m,2)
print('paired',2**50,max(map(len,machine.states.values())),machine.best()[0],machine.probes)
assert machine.best()[0]==0
