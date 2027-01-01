from functools import cache
from itertools import product,combinations_with_replacement
from pooled import profiles,project,join
from random import Random
states=0
def literal(table,rounds):
    n=len(table[0])-1
    @cache
    def frontier(rows,r):
        global states
        assert states<1000000
        states+=1
        if len({table[i][0] for i in rows})==1:return ((0,0),)
        if not r:return ()
        best={}
        for mask in range(1,1<<n):
            groups={}
            for i in rows:
                ans=sum(int(v)<<j for j,v in enumerate(table[i][1:]) if mask>>j&1)
                groups.setdefault(ans,[]).append(i)
            if len(groups)<2:continue
            rest=[frontier(tuple(g),r-1) for g in groups.values()]
            if not all(rest):continue
            cost=mask.bit_count()
            other=max(row[0][0] for row in rest[1:])
            for w,e in rest[0]:
                worst=cost+max(w,other)
                best[worst]=min(cost+e,best.get(worst,999))
        keep=[]
        for w,e in sorted(best.items()):
            if not keep or e<keep[-1][1]:keep.append((w,e))
        return tuple(keep)
    f=frontier(tuple(range(len(table))),rounds)
    frontier.cache_clear()
    return f
def task(mask,n):
    return tuple((bool(mask>>x&1),*(x>>j&1 for j in range(n))) for x in range(1<<n))
rng=Random(291)
tasks=[task(m,2) for m in range(1,15,2)]+[task(m,3) for m in range(1,255,2)]
total=0
for r in (2,3):
    f=[profiles(x,r) for x in tasks]
    for i,j in list(combinations_with_replacement(range(7),2))+[(rng.randrange(7),rng.randrange(7,len(tasks))) for _ in range(42)]:
        table=tuple((a[0] and b[0],*a[1:],*b[1:]) for a,b in product(tasks[i],tasks[j]))
        actual=project(join(f[i],f[j]))
        assert actual==literal(table,r)
        total+=1
    seen={}
    found=False
    for i,p in enumerate(f):
        k=project(p)
        if k in seen and seen[k][1]!=p:
            j,other=seen[k]
            for a,t in enumerate(f):
                if project(join(other,t))!=project(join(p,t)):
                    print('separation',r,j,i,a,k,other,p,t,project(join(other,t)),project(join(p,t)))
                    found=True
                    break
        if found:break
        seen[k]=(i,p)
    print('rounds products states distinct',r,total,states,len(set(f)))
