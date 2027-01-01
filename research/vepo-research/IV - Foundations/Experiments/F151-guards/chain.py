from itertools import product
charge=0
def tick(n):
    global charge
    charge+=n
    assert charge<480000
def build(n,clauses):
    g=[{} for _ in range(n+3)]
    a,b,c=n,n+1,n+2
    def node(p):
        g.append(p)
        return len(g)-1
    prev=a
    for clause in clauses:
        ids=[node({prev:0,abs(l)-1:int(l>0)}) for l in clause]
        prev=ids[0]
        for j in ids[1:]:
            prev=node({prev:0,j:0})
    g[a]={b:0,c:0}
    g[b]={prev:0,c:1}
    g[c]={prev:1,b:1}
    return g
def dead(g):
    for values in product([-1,0,1],repeat=len(g)):
        tick(1)
        if -1 not in values:continue
        for i,p in enumerate(g):
            if values[i]!=-1:continue
            tick(1)
            if not any(values[j]==-1 for j in p) or any(values[j] not in (-1,v) for j,v in p.items()):
                break
        else:return values
def promise(g):
    for x in product([0,1],repeat=len(g)):
        tick(len(g))
        live={i for i,p in enumerate(g) if all(x[j]==v for j,v in p.items())}
        while live:
            tick(len(live))
            nxt={i for i in live if set(g[i]) & live}
            assert len(nxt)<len(live)
            live=nxt
for n,clauses in [(1,[[1],[-1]]),(1,[[1,-1]]),(1,[[1,-1,1]]),
                  (2,[[1,2],[-2]]),(1,[[1],[1],[-1]])]:
    g=build(n,clauses)
    promise(g)
    sat=any(all(any(x[abs(l)-1]==(l>0) for l in c) for c in clauses)
            for x in product((0,1),repeat=n))
    w=dead(g)
    assert sat==(w is not None)
    print(clauses,len(g),sat,w)
print('charged',charge)
