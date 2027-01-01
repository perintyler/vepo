from collections import Counter
from itertools import product,combinations_with_replacement
from guards import Guard,Original,compile_edits
from test_itinerary import instance
from rounds import frontier
c=Counter()
def bounds(plan):
    old=dict(plan.inputs);dst=dict(plan.outputs)
    V=plan.roots
    adj={p:[q for q in V if (old[p]==dst[q] or Original(p)==dst[q] or
                p==q and old[p] is not Guard.PRESENT and not isinstance(dst[q],Original))] for p in V}
    best={}
    succ={}
    def go(i):
        c['nodes']+=1
        if i-len(succ)>2:return
        if i==len(V):
            work=2*len(V)-len(succ)
            longest=3
            for p in old.keys()-set(succ.values()):
                k=2
                while p in succ:
                    k+=1
                    p=succ[p]
                longest=max(k,longest)
            best[work]=min(best.get(work,999),longest)
            return
        p=V[i]
        for q in adj[p]:
            if q in succ.values():continue
            r=q
            while r in succ:r=succ[r]
            if r!=p or p==q:
                succ[p]=q
                go(i+1)
                del succ[p]
        go(i+1)
    go(0)
    return best
for colors,k in [(2,3),(3,2)]:
    pairs=list(product(range(colors),repeat=2))
    for chains in combinations_with_replacement(pairs,2):
        for j in range(k+1):
            for arcs in combinations_with_replacement(pairs,j):
                plan=instance(chains,arcs)
                best=bounds(plan)
                for p in [1,2,3,10]:
                    target=[]
                    for work in sorted(best):
                        depth=max(best[work],(work+p-1)//p)
                        if not target or depth<target[-1][1]:
                            target.append((work,depth))
                    got=frontier(plan,p)
                    assert [(w.work,w.depth) for w in got]==target,(plan,best,target,got)
                    for w in got:
                        assert compile_edits(x for layer in w.layers for x in reversed(layer))==plan
                    c['frontiers']+=1;c['two']+=int(len(target)==2)
    print(colors,c,flush=True)
