from itertools import product,permutations
from random import Random
from collections import Counter
from basis import learn_once
from once import _emit
rng=Random(820)
C=Counter()
def check(p,names):
    def call(on):return _emit(p,on)
    w=Counter()
    q=learn_once(names,call,work=w)
    k=len(names)
    assert w['queries']<=6*k+2
    rows=[]
    for m in range(1<<k):
        bits={i for i in range(k) if m>>i&1}
        a,b=call(bits),_emit(q,bits)
        assert a==b,(p,q,names,bits,a,b)
        rows.append(a)
    C.update(w)
    C.update(cases=1,assignments=len(rows))
    return rows
tables=[]
for row in product(['','a','b'],repeat=6):
    p=[(i,row[2*i],row[2*i+1]) for i in range(3)]
    for perm in permutations(p):
        tables.append(check(perm,[0,1,2]))
print(C,flush=True)
for j in range(4000):
    k=rng.randrange(8)
    names=list(range(k))
    rng.shuffle(names)
    p=[(i,*[''.join(rng.choices('aab',k=rng.randint(0,5))) for _ in range(2)]) for i in range(k)]
    check(p,names)
print(C,flush=True)
D=Counter()
for _ in range(100000):
    a,b=rng.sample(tables,2)
    diff=sum(x!=y for x,y in zip(a,b))
    assert not diff or diff>=2
    D[diff]+=1
print(D)
p=[(i,'',w) for i,w in enumerate(['ab','a','b','ab'])]
q=[p[3],*p[1:3],p[0]]
assert all(_emit(p,on)==_emit(q,on) for on in [(),range(4)]+[(i,) for i in range(4)]+[set(range(4))-{i} for i in range(4)])
assert _emit(p,(0,1))!=_emit(q,(0,1))
