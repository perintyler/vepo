from indexer import *
from itertools import product
from test_dictionaries import direct
rng=Random(10102)
w=Counter()
for n in range(1,9):
    for trial in range(30):
        d=Diagram(n)
        N=rng.randrange(2,8)
        m=[rng.randrange(1<<n) for _ in range(N)]
        g=[[(rng.randrange(N),rng.choice([0]+[s*i for i in labels(x) for s in [-1,1]])) for _ in range(rng.randrange(5))] for x in m]
        a,_=d.reveals(0,g,m)
        t=canonical(d,a)
        w['visits']+=d.visits+sum(map(len,g))*(1<<n)
        assert w['visits']<8000000
        zeroed={x&direct(g,m,0,x) for x in range(1<<n)}
        labels0=[sum(b<<j for j,b in enumerate(seq)) for seq in product([0,1],repeat=n)]
        items=[x for x in labels0 if x in zeroed]
        assert t.total==len(items)==d.moment(a)
        for j,x in enumerate(items):
            w['pairs']+=1
            assert t.read(j)==x and t.rank(x)==j
        for k in [-1,len(items)]:
            try:t.read(k)
            except IndexError:pass
            else:assert False
print('tiny',dict(w))
t=Dictionary('021')
for j in range(32):
    row=t.anchor(t.primary.total+rng.randrange(t.size-t.primary.total))
    index=t.primary.rank(row&mask(t.d,t.A,row))
    earlier=t.anchor(index)
    assert row!=earlier
    for name in B_NAMES:
        w['visits']+=2*sum(map(len,t.g))
        assert w['visits']<8000000
        b=direct(t.g,t.m,t.ids[name],row)
        assert b&M==M
        assert (row^earlier)&b
        assert t.address(row)>=t.primary.total
print('extra',dict(w))
