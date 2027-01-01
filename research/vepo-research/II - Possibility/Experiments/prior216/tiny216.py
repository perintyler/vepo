from prior216 import *
from functools import cache
rng=Random(216)
g=Groups(list('ab'),[(-2,1)])
w=Work()
goals=[optimize(g,v,w)[1]for v in [[0,-1],[1,0],[-1,1]]]
assert len(menu(g,goals,w))==2 and all(common(g,p,w)!=None for p in combinations(goals,2))
for case in range(95):
    n,k=rng.randrange(1,8),rng.randrange(1,8)
    g=Groups(list(range(k)),[(-i,j)for i in range(1,k+1)for j in range(1,i)if not rng.randrange(4)])
    R=[(rng.getrandbits(n),rng.getrandbits(n),rng.randrange(6),b,g.pred[b])for b in g.pred]
    w=Work()
    rows,v,bases,goals,prior=evaluate(g,R,n,w)
    legal=[x for x in range(1<<k)if not any(g.pred[b]&~x for b in bits(x))]
    masks=[]
    for x in legal:
        costs=[0]*(n+1)
        for m in range(1<<n):costs[m.bit_count()]+=sum(c for a,b,c,y,_ in R if (b if x&y else a)&m)
        assert costs==[cost(x,r)for r in rows]
        assert all(s>=t for s,t in zip(costs,v))
        masks.append(sum(1<<i for i in range(n+1)if costs[i]==v[i]))
        assert all(sum(a*b for a,b in zip(weights,costs))>=val for xx,weights,d,val in prior)
    @cache
    def search(m):
        if not m:return 0
        return 1+min(search(m&~a)for a in set(masks)if a&m)
    assert len(bases)==search((1<<(n+1))-1)
print("tested 96")
for t,n,g,R,curves in fixtures():
    if t!='192':continue
    rows,values,bases,goals,prior=evaluate(g,R,n,Work())
    print(t,[(x,runs(i for i,row in enumerate(rows)if cost(x,row)==values[i]))for x in bases])
    for i in range(n+1):
        for j in range(i):
            if common(g,[goals[i],goals[j]],Work())==None:
                print('incompatible',j,i,goals[j],goals[i])
                quit()
