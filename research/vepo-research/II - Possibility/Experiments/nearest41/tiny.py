from align import *
import random
rng=random.Random(4101)
cells=systems=vectors=joins=steps=0
def word(k):
    return [rng.randrange(3) for i in range(rng.randrange(k+1))]
def scalar(row,c,t):
    global cells
    cells+=len(t)
    assert cells<=8000000
    r=[row[0]+1]
    for j,d in enumerate(t):
        r.append(min(row[j+1]+1,r[j]+1,row[j]+2*(c!=d)))
    return r
def expand(r):
    x,l,h=r
    assert h&~l==0 and l>>n==0
    a=[x]
    for i in range(n): a.append(a[-1]+1-((l>>i)&1)-((h>>i)&1))
    return a
def check(a,b,row,bits,merging=False):
    global joins,steps,cells
    x=expand(a)
    if merging:
        joins+=1
        cells+=n+1
        y=expand(b)
        assert expand(row)==list(map(min,x,y))
        assert bits==sum((v<u)<<i for i,(u,v) in enumerate(zip(x,y)))
    else:
        steps+=1
        y=scalar(x,1,[int(bool(b&(1<<i))) for i in range(n)])
        assert y==expand(row)
        assert bits==sum((v<=u)<<i for i,(u,v) in enumerate(zip(x[1:],y[1:])))
for z in range(240):
    t=word(12)
    n=len(t)
    m=matches(t)
    sites=[(0,[word(2)])]
    for i in range(z%8): sites.extend([(1<<i,[word(3),word(3)]),(0,[word(2)])])
    cost,mask=nearest(sites,m,n,check)
    costs=[]
    for k in range(1<<(z%8)):
        vectors+=1
        seq=[c for bit,words in sites for c in words[bool(k&bit)]]
        r=list(range(n+1))
        for c in seq: r=scalar(r,c,t)
        assert r[-1]==pair(seq,m,n)
        costs.append(r[-1])
    assert cost==min(costs)==costs[mask]
    systems+=1
print(systems,vectors,cells,steps,joins)
