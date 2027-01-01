from circuit import *
from pathlib import Path
from random import Random
import itertools,json,math
base=Path(__file__).resolve().parent.parent
r=Random(6501)
w=Counter()
for trial in range(190):
    n=r.randint(1,5)
    costs=[[r.randint(-10,20) for _ in range(r.randint(1,3))] for i in range(n)]
    d=[(1<<len(c))-1 for c in costs]
    boxes=tuple(tuple((p,r.randint(1,d[p])) for p in sorted(r.sample(range(n),r.randint(1,n)))) for k in range(r.randint(0,7)))
    extra=r.randint(0,32)
    if not trial:
        d=[7,3,3]
        costs=[[1,1,9],[0,2],[0,1]]
        boxes=(((0,1),(1,2)),((0,2),(1,2)),((0,4),(2,1)))
        extra=8
    F,S=project(d,boxes,costs,w,extra)
    products=[]
    for m in itertools.product(*(range(1,v+1) for v in d)):
        w['masks']+=1
        assert w['masks']<=200000
        if any(all(m[p]&bad for p,bad in box) for box in boxes): continue
        cost=sum(max(c[b.bit_length()-1] for b in bits(x)) for c,x in zip(costs,m))
        products.append((cost,math.prod(x.bit_count() for x in m),m))
    gold=[[0]*len(c) for c in costs]
    if products:
        low=min(products)[0]
        assert F[0][0]==low
        for cost,size,m in products:
            if cost<=low+extra:
                for p,x in enumerate(m):
                    for b in bits(x):
                        j=b.bit_length()-1
                        gold[p][j]=max(gold[p][j],size)
    else: assert F is None
    assert gold==S,(trial,gold,S)
print('tiny',w)
dom,raw,costs,keys=json.loads((base/'minimax59/public.json').read_bytes())
paths=sorted(dom)
index={p:i for i,p in enumerate(paths)}
boxes=[tuple((index[p],m) for p,m in box) for box in raw]
w=Counter()
F,S=project([dom[p] for p in paths],boxes,[costs[p] for p in paths],w,20)
prev=json.loads(next(z[11:] for z in (base/'support63/result.txt').read_text().splitlines() if z.startswith('per option ')))
assert len(prev)==510
for p,b,v in prev: assert S[index[p]][b.bit_length()-1]==v
print('real',w,F[0],F[-1])
