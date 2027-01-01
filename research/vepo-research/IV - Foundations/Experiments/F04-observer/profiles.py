from itertools import product, combinations
from collections import defaultdict, Counter
def add(x,y): return tuple(a+b for a,b in zip(x,y))
def sub(x,y): return tuple(a-b for a,b in zip(x,y))
c = [(1,0),(0,1),(0,0)]
pairs = list(product(c,repeat=2))
classes = defaultdict(list)
for u,v in product(pairs,repeat=2):
    for k in product(c,repeat=4):
        observations = tuple(add(add(a,b),e) for (a,b),e in zip(product(u,v),k))
        classes[observations].append((u,v))
def signature(allowed):
    return {(sub(u[1],u[0]),sub(v[1],v[0])) for u,v in allowed}
def ambiguous(allowed):
    s = signature(allowed)
    return len({add(x,y) for x,y in s}) < len(s) and len({sub(x,y) for x,y in s}) < len(s)
hard = [obs for obs,s in classes.items() if ambiguous(s)]
print(len(classes),len(hard),Counter(len(classes[o]) for o in hard))
for o in hard[:12]:print(o,len(signature(classes[o])))
def tests(s):
    for sign in [add,sub]:
        for i in range(2):
            yield {(a,b,t): sign((a,b)[i],t) for a,b,t in s}
    for i in range(3):
        yield {u:u[i] for u in s}
def star(s):
    for rule in tests(s):
        split=defaultdict(set)
        for u,v in rule.items():split[v].add(u)
        if all(any(len(set(ans.values()))==len(g) for ans in tests(g)) for g in split.values()):
            return True
    return False
def joint(a,b):
    return [(x,y,t) for x,t in classes[a] for y,u in classes[b] if t==u]
def slope(x):return sub(x[1],x[0])
bad=set()
for i,a in enumerate(hard):
    for b in hard[i:]:
        if not star({tuple(map(slope,line)) for line in joint(a,b)}):
            bad.update([(a,b),(b,a)])
print('bad pairs',len(bad),'first profiles',len(set(a for a,b in bad)),Counter(Counter(a for a,b in bad).values()))
trans=lambda a:(a[0],a[2],a[1],a[3])
eligible={a for a,b in bad if any(trans(a)==c for c,d in bad)}
print('eligible',len(eligible))
vert={a:{b for b in eligible if (a,b) in bad} for a in eligible}
horiz={a:{b for b in eligible if (trans(a),trans(b)) in bad} for a in eligible}
cycles=[(a,b,c1,d) for a in eligible for b in horiz[a] for c1 in vert[a] for d in vert[b]&horiz[c1]]
print("cycles",len(cycles))
def square(a,b,g,d):
    return frozenset(tuple(map(slope,(x,y,t,u))) for x,y,t in joint(a,g) for z,u in classes[b] if x==z and (y,u) in classes[d])
patterns={square(*x) for x in cycles}
print('distinct',len(patterns),sorted(Counter(map(len,patterns)).items()))
from functools import lru_cache
@lru_cache(None)
def solve(s,budget):
    if len(s)<=1:return True
    if budget==0:return False
    for i,j,op in [(0,2,add),(0,2,sub)]+[(i,i,None) for i in range(4)]+[(i,j,op) for i in (0,1) for j in (2,3) for op in [add,sub]]:
        parts=defaultdict(set)
        for u in s:
            parts[op(u[i],u[j]) if op else u[i]].add(u)
        if len(parts)>1 and all(solve(frozenset(g),budget-1) for g in parts.values()):return True
    return False
print('unsolved',Counter(len(s) for s in patterns if not solve(s,3)))
