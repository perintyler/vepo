from band import *
rng=Random(1807)
total=Counter()
for n in (1,2):
    for s in itertools.product((0,1),repeat=3*n*n):
        M=[[[s[p*n*n+i*n+j] for j in range(n)] for i in range(n)] for p in range(3)]
        _,c=reduction(*M)
        total.update(c)
print('all through two',dict(total))
for n in [3,4,5,7,8,9,12,16,23,32]:
    for _ in range(4):
        size,c=reduction(*[[[rng.randrange(3)==0 for j in range(n)] for i in range(n)] for k in range(3)])
        total.update(c)
    print('diagonals',n,size,c['edits']+c['literal']+c['outputs'],c['logical'],c['union'],c['fragments'],c['bins'])
# Both shift directions. First two are deliberately bad for a scalar sweep,
# the next two are bad for packed arithmetic thanks to early exits.
for n in [64,256,1024,4096,8192]:
    for kind in ['positive','negative','biased','noise','repeated']:
        s=[rng.randrange(2) for i in range(n)]
        masks=[3 if kind in ('positive','negative','repeated') or rng.randrange(3)==0 else 1<<x for x in s]
        lists=[]
        for i in range(64):
            d=3 if kind=='repeated' else (i%(n//2))+1
            if kind in ('positive','biased','repeated'):
                changes=[(0,0,s[:d]),(n-d,n,[])]
            else:changes=[(0,d,[]),(n,n,s[n-d:])]
            lists.append(changes)
        hits,c=plan(s,masks,lists)
        total.update(c)
        if n>=4096: print(kind,n,sum(hits),dict(c))
for _ in range(80):
    n=rng.randrange(10,121)
    s=[rng.randrange(4) for i in range(n)]
    masks=[rng.randrange(1,16)|(1<<x) for x in s]
    lists=[]
    for i in range(12):
        a,b,c,d=sorted(rng.sample(range(n+1),4))
        x=rng.randrange(b-a+d-c+1)
        y=b-a+d-c-x
        lists.append([(a,b,[rng.randrange(4) for _ in range(x)]),(c,d,[rng.randrange(4) for _ in range(y)])])
    _,cost=plan(s,masks,lists)
    total.update(cost)
print('total',dict(total))
assert total['cases']<=100000 and total['fragments']<=4000000 and total['logical']<12000000

