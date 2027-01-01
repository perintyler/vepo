from joint191 import *
rng=Random(19101)
totals=Counter()
for _ in range(128):
    n=rng.randint(1,6)
    a=Groups(list(range(n)),[(-i,j) for i in range(1,n+1) for j in range(1,i) if rng.random()<0.16])
    states=[m for m in range(1<<n) if all(not a.pred[b]&~m for b in bits(m))]
    dims=(2,)*n+(1,)
    nodes=list(bits((1<<rng.randrange(2,7))-1))
    rows={j:{p:tuple((rng.randrange(2),sum(b for b in nodes if rng.random()<0.22)) for _ in range(d)) for p,d in enumerate(dims) if rng.random()<0.28} for j in nodes}
    g=Graph(dims,(0,)*len(dims),rows,nodes,Work())
    answers={x:{j:observe182(g,vector(x,n+1),j)[1] for j in nodes} for x in states}
    A=[]
    for b in a.pred:
        edges=[sum(j for j in nodes if answers[x][j]!=answers[x^b][j]) for x in states if x&b and not x&a.succ[b]]
        A.append((union(edges),reduce(and_,edges)))
    j=Joint(g,a,A)
    v,S=j.maximum()
    j.check(S,v)
    best=1
    for m in range(1<<len(nodes)):
        E=sum(b for b in a.pred if j.E[b]&m)
        out=defaultdict(set)
        for x in states:
            key=tuple(str(answers[x][b]) for b in bits(m))
            out[key].add(x&E)
            totals['points']+=1
        best=max(best,max(map(len,out.values())))
    assert best==v
    totals['cases']+=1
print(dict(totals))
