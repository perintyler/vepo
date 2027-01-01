from repeat235 import *
from atomic_groups import Groups
from collections import Counter
rng=Random(235)
w=Work()
stats=Counter()
for i in range(96):
    d=rng.randint(1,4)
    g=Groups(list(range(d)),[(-j-1,h+1)for j in range(d)for h in range(j)if not rng.randrange(4)])
    s=[rng.randint(1,3)for j in range(d)]
    A=[[rng.randint(-7,7) for j in range(d)]for t in range(rng.randint(1,4))]
    k=rng.randint(1,5)
    if not i:g,s,A,k=Groups([0],[]),[1],[[6],[-7]],4
    f=Flow()
    v,a,b,gaps,r,cert=certificate(g,s,A,k,f)
    I=[x for x in range(g.universe+1)if all(not g.pred[b]&~x for b in bits(x))]
    costs={(x,y):k*changes(s,x,y) for x in I for y in I}
    D=dict.fromkeys(I,0)
    diff=[]
    for j in range(1,20):
        for row in A:
            w.charge('pairs',len(I)**2)
            D={y:dot(row,y)+max(u-costs[x,y] for x,u in D.items())for y in I}
        u=max(D.values())-j*v
        diff.append(u)
        if j>=2*r+1:assert a<=u<=b
    if d==1:assert len(set(diff))==1
    if not i:print('review',v,a,b,diff,D)
    if len(set(diff))>1 and not stats['transient']:print('transient',g.rules,s,A,k,diff)
    stats['transient']+=len(set(diff))>1
    stats['success']+=a==b
    stats['visits']+=f.arc_visits
print(stats,w)
