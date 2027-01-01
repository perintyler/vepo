from fixed214 import *
def check(n,R,g):
    w=Work()
    O,E=vertices(R,w)
    totals=zeros()
    for m in range(1<<n):
        base=sum(c for a,b,c,*_ in R if m&a and m&b)
        value=min(sum(c for a,b,c,y,_ in R if m&(b if y&x else a))for x in range(g.universe+1) if not any(g.pred[j]&~x for j in bits(x)))
        totals[m.bit_count()]+=value-base
        totals[-1]+=value-base
    assert totals==exact(n,O,E,w)
    return 1<<n
R=[(1,0,1,2,1),(0,1,1,1,0),(2,0,1,8,4),(0,2,1,4,0)]
m=check(2,R,Groups(list("abcd"),[(-2,1),(-4,3)]))
rng=Random(214)
for trial in range(127):
    k=rng.randrange(1,8)
    n=rng.randrange(1,8)
    g=Groups(list(range(k)),[(-i,j)for i in range(1,k+1)for j in range(1,i)if rng.randrange(3)==0])
    R=[(rng.getrandbits(n),rng.getrandbits(n),rng.randrange(6),b,g.pred[b])for b in g.pred]
    m+=check(n,R,g)
print("tiny",m)
for t,n,R in graphs():
    w=Work()
    O,E=vertices(R,w)
    f=cover(O,E,w)
    table=Counter((sum(b for b,v in O.items()if v[2]>>i&1),sum(b for b,v in O.items()if v[3]>>i&1))for i in range(n))
    keys=list(table.items())
    total=0
    for i,((p,q),j) in enumerate(keys):
        total+=comb(j,2)*f(p&~q)
        for (r,s),k in keys[:i]:
            total+=j*k*f((p|r)&~(q|s))
    row=next(r.split() for r in Path(__file__).with_name('fix.log').read_text().splitlines()if r.startswith('sum '+t+' '))
    assert total==int(row[5])
    print(t,n,comb(n,2),len(table),total,w,flush=True)
    f.cache_clear()
