from cert219 import *
rng=Random(219)
total=0
for t in range(80):
    n=rng.randrange(1,8)
    k=rng.randrange(1,5)
    labels=list(dict.fromkeys(rng.getrandbits(n) for _ in range(8)))
    g=Groups(list(range(k)),[])
    R=[(rng.choice(labels),rng.choice(labels),rng.randrange(1,5),b,0)for b in g.pred]
    B=prepare(g,[r[:4]for r in R],n,Work())[0]
    samples={}
    rows=[]
    for s in range(1<<n):
        sig=sum(1<<i for i,z in enumerate(labels) if z&s)
        val=[value(R,x,s)for x in B]
        win=sum(1<<i for i,v in enumerate(val) if v==min(val))
        samples[sig]=win
        rows.append((sig,val))
    w=Work()
    p,C=constraints(samples,w)
    target=sum(min(v)for s,v in rows)
    for j in [p,rng.getrandbits(len(labels))]:
        cells=aggregate(n,labels,j,R,B,w)
        order=list(bits(j))
        direct=sum(v[cells[sum(1<<i for i,m in enumerate(order)if m&s)][1]]for s,v in rows)
        assert direct==sum(row[2]for row in cells.values())>=target
        if j==p:assert direct==target
    for j in range(1<<len(labels)):
        if j.bit_count()>=p.bit_count():continue
        d={}
        for s,a in samples.items():
            d[j&s]=d.get(j&s,-1)&a
        assert 0 in d.values()
    total+=len(rows)
print("tiny",total)
R=[(0,3,1,1,0),(0,5,1,1,0),(0,3,1,2,0),(0,6,1,2,0),(0,5,1,4,0),(0,6,1,4,0)]
B=[1,2,4]
cells=aggregate(3,[7],1,R,B,Work())
print("Sol",cells,sum(min(value(R,x,s)for x in B)for s in range(8)))
