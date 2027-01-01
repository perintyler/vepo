from selector490 import *
from types import SimpleNamespace
L=Work()
rng=Random(490)
for it in range(200):
    s=rng.randint(1,63)
    order=list(bits(s))
    rng.shuffle(order)
    S=range(5)
    roots=[]
    for i in S:
        row=[]
        for j in range(4):
            m=rng.randrange(64)&s
            row.append((m,{x:rng.randint(-3,3) for x in subsets(m)}))
        roots.append(row)
    a=s&rng.randrange(64)
    M=SimpleNamespace(roots=roots,optional=s,logic={1:(a,s^a)})
    d=DD(order,L)
    u=d.build(M,S,15,it%2)
    for x in subsets(s):
        expected=(0,-1) if it%2 and x==a else min((15+sum(z[x&m] for m,z in roots[i]),i) for i in S)
        L.charge('test',1)
        assert d.value(u,x)==expected
d=DD([1],L)
u=d.branch(1,(-1,5),(-2,5))
assert d.value(u,0)==(5,0) and d.value(u,1)==(5,1)
print(dict(L))
