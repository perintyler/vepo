from route221 import *
rng=Random(22101)
tests=cells=0
for trial in range(96):
    n,k=rng.randrange(1,8),rng.randrange(1,4)
    g=Groups(list(range(k)),[(-j,i)for i,j in combinations(range(1,k+1),2)if not rng.randrange(4)])
    R=[(rng.getrandbits(n),rng.getrandbits(n),rng.randrange(5),b,g.pred[b])for b in g.pred]
    w=Work()
    A=Model(n,g,R,w)
    masks={A.hit(s) for s in range(1<<n)}
    assert len(masks)==A.vol
    choices={s:A.audit(s)for s in masks}
    for s in range(A.all+1):
        def accepts(t):
            while t>1:
                i,l,r=A.d.nodes[t]
                t=r if s>>(i-1)&1 else l
            return bool(t)
        assert accepts(A.F)==(s in masks)
        for j,t in enumerate(A.loss):assert accepts(t)==(s in masks and not choices[s]>>j&1)
        cells+=1
    for J in range(A.all+1):
        vals={}
        for s,a in choices.items():vals[s&J]=vals.get(s&J,-1)&a
        feasible=all(vals.values())
        assert (bad(A,J)==None)==feasible
        if feasible:
            p,roots=project(A,J)
            for s in choices:assert vals[s&J]>>route(p,roots,s)[0]&1
        tests+=1
print(tests,cells)
