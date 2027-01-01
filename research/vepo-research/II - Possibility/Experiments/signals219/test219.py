from menu217 import *
from overlay_menu import prepare
from functools import cache

def transversal(cl,w):
    small=[]
    for s in sorted(cl,key=lambda s:(s.bit_count(),s)):
        w.charge("simplify",len(small))
        if not any(not r&~s for r in small):small.append(s)
    @cache
    def solve(rows):
        w.charge("hitting",1,200000)
        if not rows:return 0
        w.charge("scan",rows[0].bit_count()*len(rows))
        return min((b|solve(tuple(s for s in rows if not b&s))for b in bits(rows[0])),key=lambda z:(z.bit_count(),z))
    ans=solve(tuple(small))
    solve.cache_clear()
    return ans

def constraints(samples,w):
    cl=set()
    while True:
        pick=transversal(cl,w)
        state={}
        extra=set()
        for m,r in samples.items():
            w.charge("refine",1)
            i=pick&m
            if i in state:
                a,c=state[i]
                if not r&c:
                    extra.add(union(m^s for s in a))
                    state[i]=[m],r
                elif c&~r:
                    state[i]=a+[m],c&r
            else:state[i]=[m],r
        if not extra:return pick,cl
        cl|=extra
        if len(cl)>200000:raise OverflowError()
def sample(t,n,g,R,w):
    bases=prepare(g,[r[:4]for r in R],n,w)[0]
    sig,winners,width=system(R,bases,n,w)
    T=varying(R,bases)
    labels=sorted({p for r in T for p in r[:2]if p})
    combos=set(sig)|{0,union(sig)}
    if width<=14:
        for x in sig:combos|={s|x for s in combos}
    else:
        combos|={a|b for a,b in combinations(sig,2)}
        rng=Random(219)
        pool=list(sig)
        for _ in range(5000):
            group=rng.sample(pool,rng.randrange(1,min(16,len(pool))+1))
            combos.add(union(group))
    samples={s:winners(s)for s in sorted(combos)}
    pick,cl=constraints(samples,w)
    print(t,len(bases),width,len(sig),len(combos),len(cl),pick.bit_count(),pick,w,flush=True)
    return bases,labels,pick
if __name__=='__main__':
    for t,n,g,R,_ in fixtures():sample(t,n,g,R,Work())
