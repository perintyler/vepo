from itertools import combinations
from functools import cache
from collections import Counter
units=0
def charge():
    global units
    assert units<450000
    units+=1
for n in (5,8,11,14):
    groups=list(combinations(range(n),3))
    windows=[set(range(i,j)) for i in range(n) for j in [*range(i+1,n+1),n]]
    masks={g:sum(1<<j for j,w in enumerate(windows) if 0<len(w.intersection(g))<3) for g in groups}
    costs={g:b.bit_count()-2*n-1 for g,b in masks.items()}
    def score(ts):
        mass=sum(masks[t].bit_count() for t in ts)
        one=two=0
        for t in ts:
            b=masks[t]
            one,two=one&~b|b&~(one|two),two&~b|one&b
        r=one.bit_count()+2*two.bit_count()
        return (5*mass+r)//3,mass-n*(2*n+1),r

    @cache
    def options(v):
        if len(v)==3:return [(frozenset(v),)]
        a,*ys=v
        return [(frozenset((a,b,c)),frozenset(set(ys)-{b,c})) for b,c in combinations(ys,2)]
    @cache
    def join(p,t):
        active=[b for b in p if b&t]
        if not active:return p|{t}
        if len(active)>1:return None
        b,=active
        if len(b|t)>4:return None
        return (p-{b})|{b|t}
    def gap(ts,limit):
        counts=Counter()
        for w in windows:
            charge()
            v=tuple(i for i,t in enumerate(ts) if 0<len(w.intersection(t))<3)
            if len(v) in (3,6):counts[v]+=1
        jobs=sorted(counts,key=lambda g:(-counts[g],len(g)))
        @cache
        def opt(j,p,left):
            charge()
            if j==len(jobs):return 0
            v=jobs[j]
            wt=counts[v]
            best=left+1
            for blocks in options(v):
                charge()
                new=p
                for t in blocks:
                    new=join(new,t)
                    if new is None:break
                else:
                    if new==p:return opt(j+1,p,left)
                    best=min(best,opt(j+1,new,best-1))
                    if best==0:return 0
            if best>wt:best=min(best,wt+opt(j+1,p,best-1-wt))
            return best
        return opt(0,frozenset(),limit)
    base=(10*n*n+21*n-37)//3
    best=base+n
    sols=[]
    stats=Counter()
    candidates={i:sorted([g for g in groups if g[0]==i],key=lambda g:(costs[g],g)) for i in range(n)}
    demand=[3]*n
    def walk(i,p,extra,ts):
        global best,sols
        charge()
        while i<n and demand[i]==0:i,p=i+1,0
        if i==n:
            q,d,r=score(ts)
            if q>best:return
            stats['tested']+=1
            loss=gap(ts,best-q)
            if q+loss<best:sols=[]
            if q+loss<=best:
                best=q+loss
                sols.append((d,r,ts,q,loss))
            return
        for j in range(p,len(candidates[i])):
            charge()
            g=candidates[i][j]
            updated=extra+costs[g]
            if 5*(n*(2*n+1)+updated)>3*best:break
            if any(demand[x]==0 for x in g):continue
            for x in g:demand[x]-=1
            walk(i,j,updated,ts+[g])
            for x in g:demand[x]+=1
    walk(0,0,0,[])
    print(n,base,best,stats,Counter((q,w) for d,r,ts,q,w in sols),sols[0],units,flush=True)

print('charged incl replay',2*units)
