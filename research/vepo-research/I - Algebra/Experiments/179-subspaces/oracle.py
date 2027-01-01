from subspaces import *
from itertools import product
from random import Random
rng=Random(179)
for d in range(6):
    spaces={frozenset([0])}
    for i in range(1,1<<d):
        spaces|={s|{x^i for x in s} for s in spaces}
    tags={rank(d,s):s for s in spaces}
    assert len(tags)==size(d)==len(spaces)
    for i in range(size(d)):
        r=unrank(d,i)
        assert rank(d,r)==i and all(x in tags[i] for x in r) and 1<<len(r)==len(tags[i])
    if d<=4:
        for i,j in product(tags,repeat=2):
            assert tags[merge(d,i,j)]=={u^v for u in tags[i] for v in tags[j]}
    files=[i for i in range(1<<d) if i.bit_count()%2]
    n=len(files)
    best=0;cases=0
    for mask in range(1<<n) if d<=4 else [rng.randrange(1<<n) for _ in range(1000)]:
        w=[x for i,x in enumerate(files) if mask>>i&1]
        code=rank(d,w)
        need=sum(1<<i for i,x in enumerate(files) if any((x&v).bit_count()%2 for v in w))
        assert required(d,code,files)==need and not mask&~need
        if all((x&y).bit_count()%2 for x in w for y in w):best=max(best,len(w))
        cases+=1
    print(d,len(tags),cases,best)
D=section()
assert len(set(D))==512 and all(x.bit_count()%2 for x in D)
def q(w):return (w.bit_count()//2+(w&6).bit_count())%2
def dot(x,y):return (x&y).bit_count()%2
H=[x for x in range(0,1024,2) if not x.bit_count()%2]
assert sum(not q(x) for x in H)==120
assert all(dot(D[i],D[j])==1-q(x^y) for i,x in enumerate(H) for j,y in enumerate(H))
U={0}
for x in (6,24,96,384):U|={y^x for y in U}
blocks=set()
for x in D:
    w=(x if x&1 else x^1023)^1
    blocks.add(frozenset(x^u^(1023 if dot(w,u) else 0) for u in U))
assert len(blocks)==32
assert all(len(b)==16 and all(dot(x,y) for x in b for y in b) for b in blocks)
print(size(10),len(blocks),sorted(len(b&set(D[:256])) for b in blocks))
for _ in range(500):
    t=rng.randrange(size(10))
    assert rank(10,unrank(10,t))==t
