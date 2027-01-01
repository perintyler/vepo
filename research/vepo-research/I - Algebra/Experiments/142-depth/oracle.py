from functools import cache
from itertools import combinations,product
from collections import Counter
from depth import compile_forest,price
from test_depth import A,B,check
from guards import prefixes

def exact(d,terminal):
    # singleton fresh paths, singleton blockers, final hidden descendant
    states=[(i,0,1) for i in range(int(not terminal),d+int(not terminal))]
    states.extend((i,i,0) for i in range(1,d+int(not terminal)))
    if terminal:states.append((d,0,0))
    def bits(s):
        return sum(int(x)<<i for i,x in enumerate(s))
    yes=bits(ok for t,b,ok in states)
    masks=[bits(t>=i for t,b,ok in states) for i in range(1,d+1)]
    masks.extend(bits(b==i for t,b,ok in states) for i in range(1,d+1))
    @cache
    def go(domain):
        if not domain&yes or domain&yes==domain:return 0
        return 1+min(max(go(left),go(domain^left)) for m in masks
                     if (left:=m&domain) and left!=domain)
    res=go((1<<len(states))-1)
    return res,go.cache_info().currsize

for d in range(1,11):
    z=[exact(d,u) for u in [True,False]]
    print(d,z,flush=True)
    assert all(v==price(d) for v,n in z)
counts=Counter()
for d in range(1,81):
    path=[b'a'+b'/a'*i for i in range(d)]
    plan=compile_forest({}, {path[-1]})
    assert plan.lower==plan.upper==price(d)
    answers=[]
    for i,p in enumerate(path):
        for name in (p,p+b'/r'):
            success,n=check(plan,{name:A})
            assert success==(name!=p and i<d-1)
            if success:answers.append(n)
            counts['singletons']+=1
    answers.append(check(plan,{})[1])
    assert max(answers)==price(d)
def sets(s):
    for k in range(len(s)+1):
        for sub in combinations(s,k):
            t=set(sub)
            if all(not t.intersection(prefixes(p)) for p in t):yield t
trees=[dict(zip(sorted(t),vs)) for t in sets([b'a',b'a/b',b'a/b/x',b'a/c',b'a/d',b'z',b'z/w'])
       for vs in product([A,B],repeat=len(t))]
for labels in product(range(3),repeat=4):
    core=[b'a/b',b'a/c',b'a/f',b'z']
    ins={p:A for p,v in zip(core,labels) if v==1}
    empty={p for p,v in zip(core,labels) if v==2}
    plan=compile_forest(ins,empty)
    assert plan.upper<=plan.lower+max(0,2*len(empty)-1)
    for t in trees:
        ok,n=check(plan,t)
        assert ok==(ins.items()<=t.items() and not any(p==q or p in prefixes(q) or q in prefixes(p)
                   for p in t for q in empty))
        counts['worlds']+=1
        counts['success']+=ok
print(counts)
