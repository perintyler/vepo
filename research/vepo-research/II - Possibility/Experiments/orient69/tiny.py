from orient import *
from random import Random
from itertools import product
r=Random(6901)
work=Counter()
for trial in range(145):
    n=r.randint(2,6)
    owner={1<<i:i//2 for i in range(n)}
    rules=[]
    for _ in range(r.randint(0,7)):
        c=r.sample(range(1,n+1),r.randint(2,min(n,3)))
        c[0]*=-1
        if len(c)>2 and r.randrange(2): c[1]*=-1
        rules.append(tuple(c))
    if not trial:
        n=4
        owner={1:0,2:0,4:1,8:1}
        rules=[(-1,3),(-3,1)]
    edits={b:r.randint(-5,5) for b in owner}
    for i in range(n//2): edits[3<<(2*i)]=r.randint(-4,4)
    rep,dag,members,reduced=reduce(n,rules,Counter())
    terms=Counter()
    for m,c in edits.items(): terms[sum({idx(rep[b.bit_length()]) for b in bits(m)})]+=c
    seq,_=order(members,list(terms)+list(map(scope,reduced)))
    costs={x:sum(c for m,c in edits.items() if m&x==m) for x in range(1<<n) if all(any(bool(x&idx(abs(v)))==(v>0) for v in c) for c in rules)}
    D=min(costs.values())+r.randint(0,12)
    w=Counter()
    out=optimum((members,reduced,terms,seq),rules,owner,D,w)
    v,low,e,caps,roots,fixed,added=out
    cases=dict(unpack(roots,fixed,caps,j) for j in range(v))
    assert len(cases)==v and all(costs[x]==low+c<=D for x,c in cases.items())
    work['solves']+=w['solves']
    menus=[]
    for p in roots:
        group=sum(x for x,s in owner.items() if s==p)
        vals=sorted({x&group for x,c in costs.items() if c<=D})
        menus.append([[x for i,x in enumerate(vals) if i&0 or m>>i&1] for m in range(1,1<<len(vals))])
    if math.prod(map(len,menus))+work['menus']>100000:
        work['limit']+=1
        continue
    best=0
    for m in product(*menus):
        work['menus']+=1
        for x in product(*m):
            work['maps']+=1
            assert work['maps']<=1000000
            if costs.get(sum(x),INF)>D: break
        else: best=max(best,math.prod(map(len,m)))
    assert best==v,(trial,best,v)
    work['cases']+=1
print(work)
