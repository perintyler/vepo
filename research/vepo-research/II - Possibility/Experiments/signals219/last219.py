from cert219 import *
def all_min(samples,w):
    x,rows=constraints(samples,w)
    limit=x.bit_count()
    seen=set()
    def rec(p):
        if p not in seen and p.bit_count()<=limit:
            seen.add(p)
            w.charge("visited",1,200000)
            w.charge("checks",len(rows))
            h=min((r for r in rows if not p&r),key=lambda m:(m.bit_count(),m),default=0)
            if not h:yield p
            else:
                for b in bits(h):yield from rec(p|b)
    yield from rec(0)
for t,n,g,R,(v,u,ind,old,new) in fixtures():
    if t!='513':continue
    w=Work()
    B=prepare(g,[r[:4]for r in R],n,w)[0]
    sig,winners,width=system(R,B,n,w)
    T=varying(R,B)
    labels=sorted({p for r in T for p in r[:2]if p})
    combos=set(sig)|{0,union(sig)}|{a|b for a,b in combinations(sig,2)}
    rng=Random(219)
    pool=list(sig)
    for _ in range(5000):combos.add(union(rng.sample(pool,rng.randrange(1,min(16,len(pool))+1))))
    S={s:winners(s)for s in sorted(combos)}
    count=0
    for J in all_min(S,w):
        cells=aggregate(n,labels,J,R,B,w)
        gap=sum(z[2]for z in cells.values())-sum(v)-sum(ind)
        assert gap>=0
        count+=1
        if count<=10 or not gap:print(J,J.bit_count(),len(cells),gap)
        if not gap:break
    print("checked",count,w)
