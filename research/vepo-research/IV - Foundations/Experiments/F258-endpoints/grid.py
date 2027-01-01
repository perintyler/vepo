import os,passing,reordering
from pathlib import Path
from itertools import permutations,product
from graphlib import TopologicalSorter
assert Path(passing.__file__).parent==Path(os.environ['PYTHONPATH'])
cost=0
def tick(n=1):
    global cost
    assert cost+n<=650000
    cost+=n

def graph(n):
    A=tuple('a'+str(i) for i in range(n))
    R=tuple('r'+str(i) for i in range(n))
    B=tuple('b'+str(i) for i in range(n))
    C=tuple('c'+str(i) for i in range(n-1))
    right=A+R
    left=B+C
    free=right+left
    h=2*n-1
    P=tuple('p'+str(i) for i in range(h))
    steps=[]
    for i in range(n):
        for j in range(n):
            u,v=(A[i],R[i]) if j%2==0 else (R[i],A[i])
            k=n-1-i+j
            steps.extend([(u,k),(B[j],k),(v,k)])
        if i<n-1:steps.extend([(C[i],k),(C[i],n-2-i)])
    dag=TopologicalSorter()
    for x in free:
        levels=list(range(h)) if x in right else list(reversed(range(h)))
        for k in levels:dag.add((x,k))
        for a,b in zip(levels,levels[1:]):dag.add((x,b),(x,a))
    rules=[]
    for (x,k),(y,j) in zip(steps,steps[1:]):
        if x==y:
            assert (k<j)==(x in right)
        else:
            assert k==j and (x in right)!=(y in right)
            dag.add((y,j),(x,k))
            rules.append(((x,y),(P[k],)) if x in right else ((P[k],),(x,y)))
    order=list(dag.static_order())
    assert [item for item in order if item in set(steps)]==steps
    assert len(rules)==2*n*n+2*(n-1)
    tick(len(order))
    print('grid',n,len(P),len(free),len(order),len(rules))
    if n>6:return
    start=right+P+left
    target=left+P+right
    model=reordering.Schedule(free+P,P,tuple(rules))
    route=model.plan(start,target)
    assert route.connected and model.verify(start,target,route)
    if n<=3:
        w=start
        rows=[start]
        for p in route.swaps:
            if w[p] in P or w[p+1] in P:rows.append(w[:p]+(w[p+1],w[p])+w[p+2:])
            w=w[:p]+(w[p+1],w[p])+w[p+2:]
        rows.append(target)
        assert len(rows)==len(order)+2
        def counts(w):
            return sum(max(map(w.index,a))<min(map(w.index,b)) for b,a in rules)
        assert set(map(counts,rows))=={0,1}
        assert sum(map(counts,rows))>=len(rules)
        if n<=2:
            inferred=passing.Panel(free,P,tuple(rows)).strongest()
            assert inferred.plan(start,target).connected
        print('witnesses',sum(map(counts,rows)),len(route.swaps))
    if n==2:
        # Exhaust all interval assignments for the 7 free actions
        gaps=range(h+1)
        seen=set()
        kept=0
        for q in product(gaps,repeat=len(free)):
            tick()
            w=tuple(t for g in gaps for t in tuple(x for x,d in zip(free,q) if g==d)+P[g:g+1])
            if any(max(map(w.index,a))<min(map(w.index,b)) for a,b in rules):continue
            kept+=1
            flags=[i for i,(b,a) in enumerate(rules) if max(map(w.index,a))<min(map(w.index,b))]
            assert len(flags)<=1
            seen.update(flags)
        assert len(seen)==len(rules)
        print('feasible',kept)
for n in (1,2,3,4,5,6,10,16):graph(n)

def optimistic(m,h):
    free=tuple('abcd'[:m])
    P=tuple('pqr'[:h])
    choices=[w for w in permutations(free+P) if tuple(x for x in w if x in P)==P]
    for i,s in enumerate(choices):
        for z in choices[i+1:]:
            tick()
            g={x:sum(s.index(t)<s.index(x) for t in P) for x in free}
            f={x:sum(z.index(t)<z.index(x) for t in P) for x in free}
            color={}
            active={}
            w=0
            for x in sorted(free,key=lambda x:min(f[x],g[x])):
                lo,hi=sorted((f[x],g[x]))
                if lo==hi:continue
                active={i:b for i,b in active.items() if b>lo}
                c=next(i for i in range(m) if i not in active)
                color[x]=c
                active[c]=hi
                w=max(w,len(active))
            extra=[]
            for j in range((max(1,w)-1).bit_length()):
                early=tuple(x for x in color if (color[x]>>j&1)^(g[x]<f[x]))
                extra.append(early+P+tuple(x for x in free if x not in early))
            model=passing.Panel(free,P,(s,z,*extra)).strongest()
            assert model.plan(s,z).connected
    print('optimistic',m,h,len(choices))
for m,h in [(2,2),(3,1),(3,2),(3,3),(4,1)]:optimistic(m,h)
print('count',cost)
