from itertools import product,combinations,combinations_with_replacement
from collections import Counter
from tiers import model,optimize
from test_tiers import instance
def costs(r,d):
    unique=set()
    for t in product(range(2,d-1),repeat=r):
        # Relax to independent unlimited private parking, no elected
        # occupant allowed. During a probe even staying there is illegal.
        dist=[[int(i!=j)*999 for i in range(r)] for j in range(r)]
        for now in range(1,d+1):
            free=[i for i in range(r) if now not in (t[i],t[i]+1)]
            dist=[[min(row[i],1+min([row[j] for j in free]+[999])) if i in free else 999 for i in range(r)] for row in dist]
        unique.add(tuple(x for row in dist for x in row))
    return unique
r=3
stats=Counter()
for d in (7,8,9,10,11,12,13):
    matrices=costs(r,d)
    for arcs in combinations_with_replacement(range(9),3):
        weights=Counter(divmod(i,r) for i in arcs)
        temporal=min(sum(m[i] for i in arcs) for m in matrices)
        expected=model(range(r),weights,1+(d-4)//3)[0]
        assert temporal==expected,(d,arcs,temporal,expected)
        stats['clock']+=1
for r in range(3,6):
    pairs=list(combinations(range(r),2))
    for mask in range(1<<len(pairs)):
        edges=[e for i,e in enumerate(pairs) if mask>>i&1]
        cut=max(sum(x[u]!=x[v] for u,v in edges) for x in product(range(2),repeat=r))
        w=Counter(edges+[(v,u) for u,v in edges])
        assert model(range(r),w,3)[0]==4*len(edges)-cut
        stats['cut']+=1
print(stats,flush=True)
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
            assert s.cost-2<=v<=s.schedule.work and s.schedule.depth<=d
            stats['bfs']+=1
print(stats)
