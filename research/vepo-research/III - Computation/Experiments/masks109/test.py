from itertools import combinations,permutations
import random
def subsets(n,d):
    return [sum(1<<x for x in group) for group in combinations(range(n),d)]
def oracle(order,m):
    return next((x for x in order if m>>x&1),-1)
def design(n,d):
    masks=range(1<<n)
    lists=list(permutations(range(n),d))
    table={o:[oracle(o,m) for m in masks] for o in lists}
    obligations=[sum(1<<m for m in masks if m&D==p) for D in subsets(n,d)
                 for p in masks if p&D==p and p.bit_count()<=2]
    full=(1<<len(masks))-1
    # independently test every report can be sampled and every two
    # orderings have distinct tuples of response labels
    checks=set()
    for a,t in table.items():
        for label in (-1,*a):
            checks.add(sum(1<<m for m in masks if t[m]==label))
        for b,u in table.items():
            if a<b:checks.add(sum(1<<m for m in masks if t[m]!=u[m]))
    checks=sorted(checks,key=int.bit_count)
    best=(len(masks)+1,None)
    ok=0
    for f in range(full+1):
        cover=all(f&p for p in obligations)
        assert cover==all(f&q for q in checks)
        if cover:
            ok+=1
            best=min(best,(f.bit_count(),f))
    print(n,d,'designs',full+1,'valid',ok,'min',best[0], [m for m in masks if best[1]>>m&1],flush=True)
    return full+1
total=sum(design(n,d) for n in range(1,5) for d in range(n+1))
assert total<=1500000
rng=random.Random(109)
for n,d in [(16,3),(32,3),(48,4)]:
    ds=subsets(n,d)
    todo={D:{p for k in range(3) for p in [sum(group) for group in combinations([1<<x for x in range(n) if D>>x&1],k)]} for D in ds}
    seq=[0]
    for s in todo.values():s.discard(0)
    while todo:
        m=sum(1<<x for x in range(n) if rng.randrange(d)==0)
        touched=False
        for D in list(todo):
            if D&m in todo[D]:
                todo[D].remove(D&m)
                touched=True
                if not todo[D]:del todo[D]
        if touched:seq.append(m)
        assert len(seq)<=5000
    pairs=[0]+subsets(n,1)+subsets(n,2)
    def flips(s):return sum((x^y).bit_count() for x,y in zip(s,s[1:]+[0]))
    print(n,d,'common masks',len(seq),'changes',flips(seq),'all pair masks',len(pairs),'changes',flips(pairs),flush=True)

