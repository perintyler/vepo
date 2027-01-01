from nearest667 import *
from preference_cores import simplify_units
from itertools import product
from random import Random
def exhaustive(F,n):
    states=[frozenset(i+1 for i,b in enumerate(z) if b) for z in product((0,1),repeat=n)]
    feasible=[s for s in states if all(any((abs(t) in s)==(t>0) for t in r) for r in F)]
    if not feasible:return set()
    k=min(map(len,feasible))
    return {s for s in feasible if len(s)==k}

def tiny():
    rng=Random(667)
    counts=Counter()
    for j in range(1200):
        n=6
        F=frozenset(frozenset(i*rng.choice([1,-1]) for i in rng.sample(list(range(1,n+1)),rng.randrange(1,5))) for _ in range(rng.randrange(1,18)))
        ans=exhaustive(F,n)
        for mode in ['direct','reach']:
            node=compile_min(F,mode,Work())
            if not ans:
                assert node is None
            else:
                assert node[1]==len(ans) and {select(node,k) for k in range(node[1])}==ans
        counts[len(ans)]+=1
    print('tiny',dict(counts))
    F=frozenset(frozenset([i,i+1]) for i in range(1,401,2))
    w=Work()
    plan=compile_min(F,'reach',w)
    assert plan[:2]==(200,2**200)
    for i in [0,1,2**199,2**200-1]:assert len(select(plan,i))==200
    print('disjoint',plan[:2],dict(w))

def audit(p,j,V,B,T,D,x,r):
    w=Work()
    rows=sorted(B|T|signed(D,labels(x,D)))
    units,R=simplify_units(rows,w)
    flips0=frozenset(abs(t) for t in units if x[abs(t)]!=(t>0))
    node=compile_min(flips(B,T,D,x),'reach',Work())
    target=node[0]
    queue=[flips0]
    seen=set()
    answers=set()
    while queue:
        z=queue.pop()
        if z in seen:continue
        seen.add(z)
        w.charge('sets',1,150000)
        w.charge('cells',len(z),2000000)
        best=None
        for row in R:
            w.charge('inspect',len(row))
            if any((x[abs(t)]^(abs(t) in z))==(t>0) for t in row):continue
            choices=tuple(abs(t) for t in row if abs(t) not in z)
            if best is None or len(choices)<len(best):
                best=choices
                if not best:break
        if best is None:
            assert len(z)==target
            answers.add(z)
        elif len(z)<target:
            w.charge('arcs',len(best),400000)
            queue.extend(z|{t} for t in best)
    assert len(answers)==node[1] and {select(node,k) for k in range(node[1])}==answers
    print('audit',p,j,target,len(answers),dict(w))

if __name__=='__main__':
    tiny()
    for args in samples():
        try:audit(*args)
        except OverflowError as exc:print("unknown",args[:2],repr(exc))

