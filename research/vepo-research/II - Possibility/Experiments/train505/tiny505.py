from train505 import *
from itertools import product
def brute(t,m,v,N,raw):
    ans=[]
    words=list(t.profile)
    for j in range(t.n):
        groups=defaultdict(list)
        cost=[0,0,0]
        for x in range(1<<N):
            d=t.fixed|sum(k for k,(a,b) in m.logic.items() if a&~x or b&x)
            if not d:continue
            for s in words:
                val=2*sum(a for i,a in v[s].items() if not i or i&x)
                costs=(val,v[s][0]+sum(v[s].values()),2*sum(v[s].values()))
                cost=[a+b for a,b in zip(cost,costs)]
                col=t.columns[j][s[j]]
                keys=d&col
                if not keys:continue
                scope=0
                if raw:
                    for k,(a,b) in m.logic.items():
                        if k&col:scope|=a|b
                groups[s[j],keys,x&scope].append((s,costs))
        full=[cost[0],cost[1],cost[0],cost[2],cost[0]]
        for (_,d,_),samples in groups.items():
            choices=[]
            for i in range(3):
                if i==j:continue
                z=[0,0,0]
                for s,weights in samples:
                    hops=1+bool(t.columns[i][s[i]]&d)
                    z=[a+hops*b for a,b in zip(z,weights)]
                choices.append(z)
            u=[min(r[0] for r in choices)]
            for k in (1,2):u.extend(min((r[k],r[0]) for r in choices))
            full=[a+b for a,b in zip(full,u)]
        ans.append(full)
    return ans
w,u=Work(),Work()
rng=random.Random(505)
words=list(map(bytes,product(b'abc',repeat=3)))
for _ in range(250):
    keys=rng.sample(words,7)
    pairs=[({s for s in keys if rng.randrange(5)==0},{s for s in keys if rng.randrange(5)==0}) for _ in range(3)]
    fixed,clauses=providers(pairs,set())
    v={s:{0:6,1:rng.randrange(-2,3),2:rng.randrange(-2,3),4:rng.randrange(-2,3)} for s in rng.sample(words,10)}
    t=FileDictionary(3,fixed,fixed|clauses.keys(),dict.fromkeys(v,1),w)
    m=FileCosts(t,clauses,w)
    z,rows=scores(t,m,graph(t,m,w),v,3,u)
    assert [r[:5] for r in rows]==brute(t,m,v,3,False)
    assert [r[5] for r in rows]==[r[0] for r in brute(t,m,v,3,True)]
print('250 full policy tests by length three, both observation modes')
