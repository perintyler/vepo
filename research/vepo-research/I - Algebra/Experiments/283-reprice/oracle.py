from random import Random
from itertools import product
from guards import Leaf
from guardplan import GuardPlan,intersection,workflow
from atlas import build
from stability import Region
rng=Random(283)
x=Leaf(0o100755,b'x')
y=Leaf(0o120000,b'y')
files=[b'a/b',b'a/c',b'd',b'e/f/g']
counts=solutions=changed=0
for _ in range(160):
    states=[{p:v for p in files if (v:=rng.choice([None,x,y]))} for _ in range(6)]+[{}]
    paths={-1:[()]}
    scripts={}
    for j in range(6):
        paths[j]=[]
        for i in range(-1,j):
            if i+1<j and rng.random()>.4:continue
            paths[j].extend(p+(j,) for p in paths[i])
            scripts[i,j]=[(p,states[i].get(p),states[j].get(p)) for p in files if states[i].get(p)!=states[j].get(p)]
    def cost(p,runner):
        times=[]
        labels=[]
        work=pairs=0
        for e in zip((-1,)+p,p):
            names={k for k,old,new in scripts[e]}
            n=sum(1+len(gs)+(a.count(b'/')+1 if None in (b,c) else 0) for a,b,c,gs in runner.jobs[e])
            times.append(n+max((t for t,z in zip(times,labels) if z&names),default=0))
            pairs+=sum(len(z&names) for z in labels)
            labels.append(names)
            work+=n
        return work,max(times),pairs
    t=set().union(*(set(d) for d in states))
    plan=GuardPlan(scripts,t)
    oldspec=workflow(plan.compiled,t,optimized=False)
    runs=[]
    for runner,rows,pick in [(plan.compiled.bind({}),*build(oldspec)),(plan.runner,plan.rows,plan.select)]:
        values={p:cost(p,runner) for p in paths[5] if set().union(*(set(states[v]) for v in p))==t}
        front={p:v for p,v in values.items() if not any(u!=v and all(a<=b for a,b in zip(u,v)) for u in values.values())}
        counts+=len(values)
        assert counts<=2000000
        got={}
        for i,r in enumerate(rows):
            for v in product(*(range(n) for a,b,n in r['choices'])):
                p=tuple(pick(i,v))
                got[p]=tuple(r['cost'])
                if runner is plan.runner:
                    _,tree,ops=plan.execute({},i,v)
                    assert tree==states[5] and sum(ops.values())==front[p][0]
        assert got==front
        runs.append(set(got))
        solutions+=len(got)
    changed+=runs[0]!=runs[1]
    if all(runs):
        a=Region(oldspec,[r['cost'] for r in build(oldspec)[0]])
        b=Region(plan.spec,[r['cost'] for r in plan.rows])
        assert intersection(a,b)==len(runs[0]&runs[1])
print(counts,solutions,changed)
