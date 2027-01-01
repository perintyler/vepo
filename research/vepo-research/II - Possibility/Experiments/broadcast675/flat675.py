from cache675 import *
def best(roots,tests,w):
    # Maximize requested flips subject to all exclusions.
    def support(a):
        if id(a) not in known:
            u=frozenset().union(a.fixed,*(support(b) for b in a.children))
            w.charge("scope",len(u),2000000)
            known[id(a)]=u
        return known[id(a)]
    known={}
    universe=frozenset().union(*(support(a) for a in roots))
    cache={}
    answers=set()
    def solve(q):
        yes={i for i in q if i>0}
        no={-i for i in q if i<0}
        if not yes<=universe:return False
        memo={}
        def score(a):
            w.charge("visit",1)
            if id(a) in memo:return memo[id(a)]
            if known[id(a)].isdisjoint(yes|no):return 0
            w.charge("hit",1)
            if not a.fixed.isdisjoint(no):return -1
            n=len(yes&a.fixed)
            if a.alternative:
                m=max(score(b) for b in a.children)
                n=n+m if m>=0 else -1
            else:
                for b in a.children:
                    m=score(b)
                    if m<0:
                        n=-1
                        break
                    n+=m
            memo[id(a)]=n
            return n
        ans=any(score(a)==len(yes) for a in roots)
        del score
        return ans
    for j,q in tests:
        key=frozenset(q)
        if key not in cache:cache[key]=solve(key)
        if cache[key]:answers.add(j)
    w.charge("queries",len(cache))
    return answers
def verify(a,tests):
    tests=list(enumerate(tests))
    roots=list(a.plans.values())
    w=Work()
    scalar=Work()
    passed,U=matches(roots,pack(tests,w),w)
    assert passed==best(roots,tests,scalar)
    print('compare',len(tests),len(passed),sum(p.count for p in roots),dict(w),dict(scalar))
    return passed
def family(n):
    x={i:False for i in range(1,2*n+1)}
    F={(i,i+1) for i in range(1,2*n+1,2)}
    a=LiftFront(x,F,{},[])
    assert sum(p.count for p in a.plans.values())==1<<n
    if n==512:
        from lift_front import Plan
        c,=a.plans
        root=a.plans[c]
        stack=[root]
        factors=[]
        while stack:
            item=stack.pop()
            if item.alternative or item.fixed:factors.append(item)
            elif item.children:stack.extend(item.children)
            else:assert item.count==1 and not any(item.cost)
        assert len(factors)==n and all(q.count==2 for q in factors)
        assert tuple(sum(q.cost[i] for q in factors) for i in range(3))==c
        a.plans[c]=Plan(c,root.count,frozenset(),tuple(factors),False)
    # Independent triples and a global assignment with one bad pair.
    tests=[q for i,j in sorted(F) for q in ((i,j),(-i,-j),(i,-j),(-i,j))]
    tests.extend([tuple(range(1,2*n+1,2)),tuple(range(1,2*n+1,2))+(2,)])
    assert verify(a,tests)=={i for i in range(4*n) if i%4>=2}|{4*n}
def native():
    p,j,V,B,T,D,x,r=next(a for a in samples() if a[:2]==((16,0),9))
    F=B|T
    H={q for q in F if not valid(x,[q])}
    obs={i:tuple(k[2:4]) for i,k in enumerate(dict(records())[p])}
    ix=LiftFront(x,H,{},[])
    assert sum(a.count for a in ix.plans.values())==192631799808
    tests=[]
    targets=[]
    def register(tag,q):
        if -TRUE in q:return
        tests.append(tuple(-abs(i) if holds(x,i) else abs(i) for i in q if i!=TRUE))
        targets.append(tag)
    for q in sorted(F):register((0,q),tuple(-i for i in q))
    for kind,d in [(1,D),(2,obs)]:
        for k,q in d.items():
            if all(holds(x,t) for t in q):
                for t in q:register((kind,k),[-t])
            else:register((kind,k),q)
    ids=verify(ix,tests)
    found={targets[i] for i in ids}
    counts=Counter(k for k,j in found)
    assert (len(H)+counts[0],counts[1],counts[2])==(408,132,410)
    print("refine",len(H),sorted(counts.items()))
if __name__=='__main__':
    for n in [2,16,128,512]:family(n)
    native()
