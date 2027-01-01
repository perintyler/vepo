from itertools import combinations,permutations,product
from collections import Counter
from random import Random
from palette import collision,rows,_base
from gadgets import instance
rng=Random(115)
C=Counter()
def parts(n):
    if not n:yield ();return
    for p in parts(n-1):
        for i in range(max(p,default=-1)+2):yield p+(i,)
def eq(w,p):
    return all(w[i]==w[j] for i,j in combinations(range(len(w)),2) if p[i]==p[j])
def check(p,s,w,q,witness,brute=True):
    def transcript(row):
        return tuple(row[j]-row[i] for i,j in s)+tuple(row[i]==row[j] for i,j in w)
    if witness is not None:
        x,y=witness
        assert eq(x,p) and not eq(y,p) and transcript(x)==transcript(y)
        assert all(0<=a<q for a in x+y)
        C.update(witness=1)
    if not brute:return
    seen={}
    for row in product(range(q),repeat=len(p)):
        truth=eq(row,p)
        if seen.setdefault(transcript(row),truth)!=truth:break
    else:
        assert witness is None
        return
    assert witness is not None
pairs=list(combinations(range(3),2))
subsets=[[e for i,e in enumerate(pairs) if k>>i&1] for k in range(8)]
for p,s,w,q in product(parts(3),subsets,subsets,range(2,6)):
    check(p,s,w,q,collision(p,s,w,q))
    C.update(small=1)
for n in [4,5,6]:
    pairs=list(combinations(range(n),2))
    for _ in range(150):
        p=rng.choice(list(parts(n)))
        s=[e for e in pairs if rng.randrange(4)==0]
        w=[e for e in pairs if rng.randrange(3)==0]
        check(p,s,w,3,collision(p,s,w,3))
        C.update(random=1)
for n in range(1,5):
    arcs=list(permutations(range(n),2))
    masks=range(1<<len(arcs)) if n<=3 else rng.sample(range(1<<len(arcs)),100)
    s=[(t+i,t+i+1) for t in (0,n) for i in range(n-1)]
    p=list(range(n))*2
    for k in masks:
        a=[e for i,e in enumerate(arcs) if (k>>i)&1]
        w=[(i,n+j) for i,j in a]
        for q in range(2,8):
            v=rows(n,a,q)
            check(p,s,w,q,v,n<=3 and q<=4)
            assert (v is None)==(collision(p,s,w,q) is None)
            C.update(rows=1)
print(C,flush=True)
def works(t,weak):
    blocks=[i//2 for i in range(len(t))]
    found=_base(blocks,len(t)//2,t,weak,3)
    for labels in product(range(3),repeat=len(t)//2):
        x=[labels[i] for i in blocks]
        y=[a+b for a,b in zip(x,t)]
        if all(0<=a<3 for a in y) and all((x[i]==x[j])==(y[i]==y[j]) for i,j in weak):
            assert found is not None
            return True
    assert found is None
    return False
for x,y in product(range(-2,3),repeat=2):
    assert works([x,y,x,y],[(0,3)])==(x==y or max(x,y,0)-min(x,y,0)==1)
    C.update(guard=1)
for x,y,z in product(range(-2,3),repeat=3):
    ok=works([x,y,y,x,x,z],[(0,2),(3,5)])
    if y==z:assert ok==(x==y)
    if max(x,y,z,0)-min(x,y,z,0)<=1:assert ok==(x in (y,z))
    C.update(relation=1)
for clauses in [[(1,1,1)],[(-1,-1,-1)],[(1,1,1),(-1,-1,-1)],[(1,-1,1)]]:
    p,s,w=instance(1,clauses)
    v=collision(p,s,w,3)
    check(p,s,w,3,v,False)
    assert bool(v)==any(all(any((i>0)==a for i in clause) for clause in clauses) for a in (False,True))
    C.update(cnf=1)
print(C)
