from functools import cache
from itertools import combinations_with_replacement,product
from collections import Counter
def bits(m):
    while m:
        yield m&-m
        m&=m-1
def union(rows):
    z=0
    for m in rows:z|=m
    return z
def matching(rows):
    right={}
    def go(i,seen):
        for x in bits(rows[i]):
            if x in seen:continue
            seen.add(x)
            if x not in right or go(right[x],seen):
                right[x]=i
                return True
        return False
    for i in range(len(rows)):go(i,set())
    return {i:x for x,i in right.items()}
def schedule(rows):
    mat=matching(rows)
    return list(mat.items())+[(i,None) for i in range(len(rows)) if i not in mat]
def run(rows,active,plan):
    known=0
    for i,x in plan:
        if x is None:
            options=rows[i]&~known or rows[i]
            x=options&-options
        assert x&rows[i]
        if active>>i&1:known|=x
    return known.bit_count()
@cache
def edge(rows,needed):
    if not rows:return 0 if not needed else 1000
    group=rows[0]
    best=1000
    while group:
        best=min(best,group.bit_count()+edge(rows[1:],needed&~group))
        group=(group-1)&rows[0]
    return best
@cache
def game(todo,live,known):
    assert game.cache_info().currsize<1000000
    if not todo:return len(matching(live))-known.bit_count()
    best=len(todo)+len(live)
    for i,g in enumerate(todo):
        if i and g==todo[i-1]:continue
        rest=todo[:i]+todo[i+1:]
        dead=game(rest,live,known)
        if dead>=best:continue
        for choice in bits(g&~known or g&-g):
            val=game(rest,tuple(sorted(live+(g,))),known|choice)
            best=min(best,max(dead,val))
            if not best:return best
    return best
stats=Counter()
witness={}
num=0
for n in range(1,7):
    for rows in combinations_with_replacement(range(1,8),n):
        plan=schedule(rows)
        rank=len(matching(rows))
        if n<=5:
            g=game(rows,(),0)
            stats['game',g]+=1
        for active in range(1<<n):
            num+=1
            live=tuple(g for i,g in enumerate(rows) if active>>i&1)
            z=union(live)
            optimum=n-len(live)+edge(live,z)
            r=len(matching(live))
            assert optimum==n+z.bit_count()-r
            saved=run(rows,active,plan)
            gap=r-saved
            assert 0<=gap<=min(n-len(live),n-rank,r//2)
            assert 3*gap<=optimum
            stats['gap',gap]+=1
            witness.setdefault(gap,(rows,active,plan,optimum,gap))
    print('size',n,num,stats,flush=True)
for rows in ((3,3,5,5,6,6),tuple(sorted((5,6,9,10)*2)),tuple(sorted(x|y for x in (1,2,4) for y in (8,16,32)))):
    value=game(rows,(),0)
    print('family',rows,value,game.cache_info(),flush=True)
    assert value>=1
print('first',witness)
print('edge cache',edge.cache_info())
assert num<=500000

