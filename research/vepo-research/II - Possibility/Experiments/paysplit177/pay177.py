from rank176 import *
def combine(x,y):
    if x is None or y[0]<x[0]:return y
    if y[0]>x[0]:return x
    return (x[0],x[1]+y[1],min(x[2],y[2]))
def join(a,b,w):
    w.charge('products',len(a)*len(b))
    out=[None]*(len(a)+len(b)-1)
    for i,(v,c,m) in enumerate(a):
        for j,(u,d,h) in enumerate(b,i):
            out[j]=combine(out[j],(v+u,c*d,m|h))
    return out
def normalize(R,m):
    out=Counter()
    for v,a in R:
        assert v>0
        if m&a:out[m&a]+=v
    return tuple((v,a) for a,v in sorted(out.items()))
def split(R,w):
    comps=[]
    for v,a in R:
        keep=[]
        w.charge('intersections',len(comps))
        for s in comps:
            if a&s:a|=s
            else:keep.append(s)
        comps=keep+[a]
    return comps
def free(m):
    out=[(0,1,0)]
    chosen=0
    for i,q in enumerate(bits(m),1):
        chosen|=q
        out.append((0,comb(m.bit_count(),i),chosen))
    return out
def solve(n,rows,w):
    @cache
    def dp(m,R):
        w.charge('states',1)
        w.charge('term',len(R))
        w.charge('rank',m.bit_count()+1,1000000)
        if not R:return free(m)
        comps=split(R,w)
        leftover=m^union(comps)
        if len(comps)>1 or leftover:
            w.charge('filter',len(comps)*len(R))
            tabs=[dp(s,tuple((v,a) for v,a in R if s&a)) for s in comps]
            if leftover:tabs.append(dp(leftover,()))
            tabs.sort(key=len)
            res=tabs[0]
            for tab in tabs[1:]:res=join(res,tab,w)
            return res
        v,a=max(R,key=lambda x:(x[1].bit_count(),x))
        if a==m:
            rest=dp(m,tuple(t for t in R if t!=(v,a)))
            return [rest[0]]+[(u+v,d,h) for u,d,h in rest[1:]]
        w.charge('branches',1)
        pay=dp(m,tuple(t for t in R if t!=(v,a)))
        avoid=dp(m^a,normalize(R,m^a))
        ans=[(u+v,d,h) for u,d,h in pay]
        for k,row in enumerate(avoid):ans[k]=combine(ans[k],row)
        return ans
    try:
        m=(1<<n)-1
        assert all(a==b for v,a,b in rows)
        return dp(m,normalize([(v,a) for v,a,b in rows],m))
    finally:dp.cache_clear()
def check():
    rng=Random(17701)
    count=0
    for case in range(128):
        n=rng.randrange(1,11)
        R=[(rng.randrange(1,10),a,a) for a in rng.choices(range(1<<n),k=rng.randrange(19))]
        ref=[None]*(n+1)
        for q in range(1<<n):
            count+=1
            j=q.bit_count()
            ref[j]=combine(ref[j],(cost(q,R),1,q))
        assert solve(n,R,Limits())==ref
    print("tiny",count,flush=True)
def greedy(n,R,w):
    extra={j:sum(v for v,a,b in R if j&a) for j in bits((1<<n)-1)}
    w.charge("initial",n*len(R))
    cur=0
    L=[0]
    while extra:
        w.charge('score',len(extra)+len(R))
        j=min(extra,key=lambda b:(extra[b],b))
        L.append(L[-1]+extra.pop(j))
        for v,a,b in R:
            if j&a and not a&cur:
                w.charge('update',a.bit_count())
                for k in bits(a^j):extra[k]-=v
        cur|=j
    return L
def run():
    check()
    for t,n,s,R in tables():
        w=Limits()
        try:
            L=solve(n,R,w)
            G=greedy(n,R,w)
            assert all(m.bit_count()==k and 0<c<=comb(n,k) and cost(m,R)==v<=G[k] for k,(v,c,m) in enumerate(L))
            loss=[g-v for g,(v,c,m) in zip(G,L)]
            print(t,s,[64+2*k+L[k][0] for k in [1,10,n//2,n]],sum(v>0 for v in loss),max(loss),dict(w),flush=True)
        except OverflowError as er:print('abstain',t,s,er,dict(w),flush=True)
if __name__=='__main__':run()
