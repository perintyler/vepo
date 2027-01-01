from dataclasses import replace
from itertools import product
from random import Random
from collections import Counter
from pins import Edit
from oracle import outputs
from menu import minimum

def verify(source,edits,menus):
    costs=[{},{}]
    for choice in product(*(range(len(m)) for m in menus)):
        selected=[m[j] for m,j in zip(menus,choice)]
        c=sum(x for x,y in selected)
        trial=[replace(e,starts=pos) for e,(x,pos) in zip(edits,selected)]
        results=outputs(source,trial)
        assert results
        if len(set(results.values()))==1:
            costs[0][choice]=c
        if len(results)==1:
            costs[1][choice]=c
        stats['decisions']+=1
        stats['tuples']+=len(results)
    for exact in range(2):
        answer=minimum(source,edits,menus,exact)
        if answer is None:
            assert not costs[exact]
        else:
            c,choice=answer
            assert c==min(costs[exact].values())==costs[exact][choice]
    stats['menus']+=1
    if costs[0] and not costs[1]:
        stats['bytes_only']+=1
    if costs[1] and min(costs[0].values())<min(costs[1].values()):
        stats['strict']+=1

stats=Counter()
rng=Random(9)
for _ in range(1000):
    source=bytes(rng.choices(b'ab',k=rng.randint(2,8)))
    edits,menus=[],[]
    start=0
    while len(edits)<4 and start<=len(source):
        p=rng.randint(start,len(source))
        old=source[p:p+rng.randrange(3)]
        new=bytes(rng.choices(b'ab',k=rng.randrange(3)))
        candidates=tuple(i for i in range(len(source)+1) if source.startswith(old,i))
        edits.append(Edit(old,new,p,candidates))
        menus.append([(rng.randrange(6),tuple(i for i in candidates if i==p or rng.randrange(2)))
                      for k in range(rng.randint(1,3))])
        start=p+len(old)+1
    verify(source,edits,menus)
print(dict(stats))
