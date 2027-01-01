from itertools import product,permutations
from random import Random
from guards import Leaf,prefixes
from causality import CausalProgram
rng=Random(282)
x=Leaf(0o100644,b'x')
names=[b'a/u',b'a/v',b'b',b'c']
tests=scheduled=cases=0
for _ in range(160):
    scripts={}
    states=[{f for f in names if rng.randrange(2)} for _ in range(5)]+[set()]
    for j in range(5):
        for i in range(-1,j):
            if i+1<j and rng.randrange(3):continue
            scripts[i,j]=[(p,x if p in states[i] else None,x if p in states[j] else None)
                          for p in sorted(states[i]^states[j])]
    plan=CausalProgram(scripts)
    walks={-1:[()]}
    for e in sorted(scripts):
        walks.setdefault(e[1],[]).extend(p+(e,) for p in walks[e[0]])
    possible=set()
    labels={e:{p for p,a,b in row} for e,row in scripts.items()}
    for path in walks[4]:
        for order in permutations(path):
            if any(a>b and labels[a]&labels[b] for k,b in enumerate(order) for a in order[:k]):continue
            scheduled+=1
            # With host a, the first job below a reaches the failing ancestor guard.
            for e in order:
                hit=next((p for p,a,b in scripts[e] if p.startswith(b'a/')),None)
                if hit:
                    possible.add((e,hit))
                    break
            for host in ({},{b'a':x},{b'a/u/z':x},{b'a/v':x},{b'a/other':x}):
                tests+=1
                assert tests<=2000000
                route=(-1,)+tuple(b for a,b in path)
                before=plan.execute(host,route,{},order)[0]
                after=plan.execute(host,route,plan.capacity,order)[0]
                assert before==after
    for e,row in plan.jobs.items():
        for p,old,new,guards in row:
            for key,optional in guards:
                if key==b'a':
                    cases+=1
                    assert optional==((e,p) not in possible)
print(scheduled,tests,cases)

def sat_dag(n,clauses):
    m={}
    v=-1
    source=b'a/source'
    carry=b'carry'
    def name(lit):return str(lit).encode()
    for choices in [[(source,name(i)),(source,name(-i))] for i in range(1,n+1)]+[
                       [(name(lit),carry) for lit in c] for c in clauses]:
        stop=v+len(choices)+1
        for i,(p,q) in enumerate(choices,v+1):
            m[v,i]=[(p,None,x),(q,None,x)]
            m[i,stop]=[(p,x,None),(q,x,None)]
        v=stop
    m[v,v+1]=[(carry,None,x),(b'a/b',None,x)]
    program=CausalProgram(m)
    return dict(program.jobs[v,v+1][-1][-1])[b'a']

truth=0
for n in range(1,6):
    for k in range(80):
        formula=[[rng.choice((-1,1))*rng.randrange(1,n+1) for _ in range(3)] for j in range(k%13)]
        sat=any(all(any(bits[abs(z)-1]==(z>0) for z in c) for c in formula) for bits in product((0,1),repeat=n))
        truth+=sat
        assert sat_dag(n,formula)!=sat
print(400,truth)
