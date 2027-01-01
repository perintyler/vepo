from contingent import *
import math
from itertools import combinations
from functools import cache
from random import Random
B,rows=json.load(open('game.json'))
dom,boxes,costs,order=json.load(open('public.json'))
def price(p,m):
    return max(c for i,c in enumerate(costs[p]) if (m>>i)&1)
total=B.copy()
for p,n,ops in rows:
    assert n==B[p].bit_count() and ops==sorted(ops)
    for c,b in ops:
        assert b&(b-1)==0 and b and not total[p]&b and dom[p]&b
        assert price(p,b)-price(p,B[p])==c>=0
        total[p]|=b
assert sorted([[p,b] for p,n,ops in rows for c,b in ops])==sorted(order)
assert all(any(not total[p]&m for p,m in box) for box in boxes)
assert sum(price(p,m) for p,m in B.items())==12243
assert math.prod(m.bit_count() for m in B.values())==16
rows=sorted(rows,key=orders()[0])
values,policy,slab,stride,count=contingent(rows,96,20,2)
assert values[2*slab+20*stride+89]>=10**12
stats=Counter()
def walk(i,e,q,f,V,C,t,h,passes):
    stats['nodes']+=1
    assert stats['nodes']<=300000
    assert e>=0 and q>=0 and f>=0
    if i==len(rows):
        assert V>=10**12 and C<=20
        stats['leaves']+=1
        stats['min']=min(stats.get('min',10**30),V)
        stats['max']=max(stats['max'],89-q)
        stats['fails'+str(2-f)]+=1
        return
    p,n,ops=rows[i]
    act=policy[i][t,h][f*slab+e*stride+q]
    if act==2:
        b=ops[t][1]
        walk(i,e,q-1,f,V,C,t+1,h,passes|b)
        if f: walk(i,e,q-1,f-1,V,C,t+1,h+1,passes)
    else:
        assert act in (0,1)
        m=B[p]|(passes if act else 0)
        extra=price(p,m)-price(p,B[p])
        allowance=ops[t-1][0] if act and t>h else 0
        assert extra<=allowance
        walk(i+1,e-allowance,q,f,V*m.bit_count(),C+extra,0,0,0)
walk(0,20,89,2,1,0,0,0,0)
print('replay',stats,'root',values[2*slab+20*stride+89])
r=Random(5901)
calls=0
for j in range(151):
    n=r.randint(3,8)
    f=r.randint(0,2)
    groups=[r.sample(range(n),r.randint(1,n)) for _ in range(8)]
    if not j:
        n,f,groups=4,1,[[0,1],[2,3]]
    supports=[sum(1<<i for i in row) for row in groups]
    U=(1<<n)-1
    worst=max(min([s.bit_count() for s in supports if not s&sum(D)]+[100]) for D in combinations([1<<i for i in range(n)],f))
    if worst==100: continue
    @cache
    def play(good,bad):
        global calls
        calls+=1
        if any(s&good==s for s in supports): return 0
        vals=[]
        for i in range(n):
            b=1<<i
            if (good|bad)&b: continue
            v=play(good|b,bad)
            if bad.bit_count()<f: v=max(v,play(good,bad|b))
            vals.append(v)
        return 1+min(vals)
    answer=play(0,0)
    assert worst+f<=answer<=min(n,(f+1)*worst)
    if not j: assert answer==4
    stats['tiny']+=1
    play.cache_clear()
assert calls<=10**6
print('tiny',stats['tiny'],calls)
