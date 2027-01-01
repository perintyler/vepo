from collections import defaultdict,Counter
from itertools import product
from order_blocks import Work
from price_pruning import refuted,TRUE
from repair_relation import transversals
from repair_rules import scope,toggle,toggled,valid,labels,holds

def cover(F,G,D,K,w,both=True):
    if len(G)>10:raise OverflowError("guards")
    C=list(F)
    def y(t):return t if abs(t)==TRUE else t+(TRUE if t>0 else -TRUE)
    def flip(i):return 3*TRUE+i
    def event(i):return 4*TRUE+i
    incidence=defaultdict(set)
    for j,g in enumerate(G):
        C.append((event(j),*g))
        C.extend((-event(j),-t) for t in g)
    def add(row,hard):
        r=tuple(row)
        H=scope(r)
        w.charge("index",len(H)*len(row),2000000)
        for i in H:
            if i<=0 or i>=TRUE:raise ValueError(i)
            incidence[i].add((r,hard,H))
    for r in F+G:
        add(r,True)
        if both:C.append(tuple(map(y,r)))
    for r in D.values():
        add(r,False)
        if both:
            for t in r:
                C.append((*(-v for v in r),y(t)))
                C.append((*(-y(v) for v in r),t))
    for p,r,n in K:
        if n<0:raise ValueError(n)
        add(r,False)
    if both:
        for i in incidence:
            C.extend([(-flip(i),i,y(i)),(-flip(i),-i,-y(i))])
    w.charge('theory',sum(map(len,C)),2000000)
    plan={}
    def stamp(bad):
        return tuple(event(j) if g in bad else -event(j) for j,g in enumerate(G))
    def accepted(proposals):
        jobs=[]
        def process():
            w.charge('batches',1)
            results=refuted(C,[pins for _,pins in jobs],w)
            for (job,pins),blocked in zip(jobs,results,strict=True):
                if not blocked:yield job
            jobs.clear()
        for job,pins in proposals:
            w.charge('pins',len(pins),2000000)
            w.charge('tests',1,200000)
            jobs.append((job,pins))
            if len(jobs)==1024:yield from process()
        if jobs:yield from process()
    def initial():
        for bits in product([False,True],repeat=len(G)):
            bad=tuple(g for g,b in zip(G,bits) if b)
            yield bad,stamp(bad)
    for bad in accepted(initial()):plan[bad]=set()
    def hits():
        for bad in plan:
            for S in sorted(transversals(bad,w),key=lambda s:(len(s),sorted(s))):
                yield (bad,S),stamp(bad)+(tuple(map(flip,S)) if both else ())
    def expand(front):
        for bad,S in front:
            seen=set()
            for i in S:
                for row,hard,H in incidence[i]:
                    if (row,hard) in seen:continue
                    seen.add((row,hard))
                    w.charge('incidence',len(row))
                    # On a failure the selected intermediate assignment
                    # falsifies the clause or activates the conjunction.
                    pins=toggled(row,S)
                    if hard:pins=tuple(-t for t in pins)
                    for j in H-S:
                        T=S|{j}
                        if T in plan[bad]:continue
                        w.charge('edges',1,200000)
                        yield (bad,T),stamp(bad)+pins+(tuple(map(flip,T)) if both else ())
    batch=hits()
    while True:
        front=[]
        for bad,S in accepted(batch):
            if S in plan[bad]:continue
            w.charge('states',1,200000)
            w.charge('cells',len(S)+len(bad),2000000)
            plan[bad].add(S)
            front.append((bad,S))
        if not front:return plan
        w['levels']+=1
        batch=expand(front)

def price(x,y,S,K):
    diff=[(p,n) for p,r,n in K if all(holds(x,t) for t in r)!=all(holds(y,t) for t in r)]
    return len(S),len({p for p,n in diff}),sum(n for p,n in diff)
def all_masks(F,G,D,K,plan,x):
    assert valid(x,F)
    bad=tuple(g for g in G if not valid(x,[g]))
    keep=defaultdict(set)
    for S in plan.get(bad,()):
        y=toggle(x,S)
        if valid(y,F+G) and labels(x,D)==labels(y,D):
            keep[price(x,y,S,K)].add(S)
    return {k:v for k,v in keep.items() if not any(z!=k and all(a<=b for a,b in zip(z,k)) for z in keep)}

if __name__=='__main__':
    from data647 import data
    for p,V,F,G,D,chunks in data():
        K=[(path,(r,g),b) for path,j,r,g,b,_ in chunks]
        for both in (True,False):
            w=Work()
            try:
                plan=cover(F,G,D,K,w,both)
                print("done",p,both,len(plan),sum(map(len,plan.values())),max(map(len,plan.values())),max(len(S) for A in plan.values() for S in A))
            except OverflowError as e:print("unknown",p,both,str(e))
            print("work",p,both,dict(w))
