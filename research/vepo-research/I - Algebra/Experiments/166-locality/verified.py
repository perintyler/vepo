from itertools import product, combinations
from collections import Counter
from guards import *
from eight import independent
from test_tiers import instance
from locality import solve
from tiers import optimize
# A+2 extremal source parking. Each letter identifies a region.
rows=[
 [('a/y','c/p'),('b/x','c/q')],
 [('a/x','a')],
 [('a','a/x')],
 [('aPLACE','a/y'),('c/q','a/p'),('b/y','b'),('c/y','a/q')],
 [],
 [('c/x','c')],
 [('c','c/x')],
 [('b','c/y')],
 [('a/p','b/x'),('a/q','b/y')]]
rows[3][0]=('c/p','a/y')
atoms=[[move(p.encode(),q.encode()) for p,q in row] for row in rows]
assert all(independent(row) for row in atoms)
z=compile_edits(sum(atoms,[]))
assert z and z.roots==(b'a',b'b',b'c') and solve(z,9).lower==12
print('late parking',len(rows),sum(map(len,rows)),solve(z,9).lower)
# Temporal constraints on all selected lifetime combinations. A deficit's
# first move can be its own root activation. Check each propagated link.
counts=Counter()
for d in range(7,10):
    windows=[(a,b) for a in range(2,d-1) for b in range(a+1,d)]
    for w in product(windows,repeat=3):
        A=min(a for a,b in w);B=max(a for a,b in w)
        if B-A<3:continue
        counts['clocks']+=1
        for s,(x,_) in enumerate(w):
            if x>A+2:continue
            for t,(y,f) in enumerate(w):
                for k,(a,b) in enumerate(w):
                    # Token owns k from a to b. At equality it must
                    # address its own selected root on that leg.
                    if a>x or a==x and k!=s or b<f or b==f and k!=t:continue
                    if y>=A+3 and (y-A)//3==(B-A)//3:
                        assert a<=A+2 and b>=B and k!=t
                        counts['start']+=1
                    if y<=A+2 and f>=B and k!=t:
                        assert a<=A+2 and b>f
                        counts['next']+=1
print(counts,flush=True)
for r in range(3,6):
    pairs=list(combinations(range(r),2))
    for mask in range(1<<len(pairs)):
        edges=[e for i,e in enumerate(pairs) if mask>>i&1]
        cut=max(sum(x[u]!=x[v] for u,v in edges) for x in product(range(2),repeat=r))
        arcs=edges+[(v,u) for u,v in edges]+[(i,i) for i in range(r)]*2
        plan=instance(r,arcs)
        z=solve(plan,10)
        assert z.exact and z.lower==4*(len(edges)+r)-cut
        counts['cut']+=1
print(counts,flush=True)
stats=Counter()
# Round search. Four distinct survivors, two roots with unlimited strict
# slots, optional disposable root constants. Track touched root mask.
states=[]
for loc in product(range(4),repeat=4):
    for scratch in range(4):
        if all((not ((scratch>>i)&1) or not any(x%2==i for x in loc)) and
               (i+2 not in loc or sum(x%2==i for x in loc)==1) for i in range(2)):
            states.append((loc,scratch))
def valid(a,b):
    x,s=a;y,t=b
    for i in range(2):
        if (s|t)>>i&1 and any(v%2==i for v in x+y):return False
        if i+2 in x+y and len({k for k,v in enumerate(x) if v%2==i}|{k for k,v in enumerate(y) if v%2==i})>1:return False
    return True
edges={a:[] for a in states}
for a,b in product(states,repeat=2):
    if valid(a,b):
        x,s=a;y,t=b
        cost=sum(p!=q for p,q in zip(x,y))+max((s&~t).bit_count(),(t&~s).bit_count())
        edges[a].append((b,t|sum(1<<i for i in range(2) if i+2 in y),cost))
dist={(((0,0,1,1),0),0):0}
for d in range(1,14):
    alt={}
    for (a,h),work in dist.items():
        for b,m,cost in edges[a]:
            stats['arcs']+=1
            key=b,h|m
            alt[key]=min(alt.get(key,999),work+cost)
    dist=alt
    if d>=7:
        for result in product(range(2),repeat=4):
            if sum(result)!=2:continue
            z=instance(2,list(zip((0,0,1,1),result)))
            s=optimize(z,d)
            v=dist[((result,0),3)]
            assert s.cost<=v<=s.schedule.work and s.schedule.depth<=d
            local=solve(z,d)
            if local.exact:
                assert v==local.lower
                stats["equal"]+=1
            stats['bfs']+=1
print(stats)
