from pay177 import *
def merged(n,A,B):
    t=[]
    for R in (A,B,A+B):
        w=Limits()
        t.append(solve(n,R,w))
    x,y,z=t
    best=[]
    duplicate=[]
    for a,b,c in zip(x,y,z,strict=True):
        u,v,m=combine(a,b)
        assert c[0]>=a[0]+b[0]
        over=c[1] if c[0]==2*u else 0
        assert 0<v-over and (not over or over<=min(a[1],b[1]))
        best.append((u,v-over,m))
        duplicate.append(over)
    return x,y,best,duplicate,dict(w)
def signed(A,B,w):
    def pack(R):
        d=Counter()
        for v,a in R:
            if a:d[a]+=v
        return tuple((v,a) for a,v in sorted(d.items()) if v)
    @cache
    def dp(R):
        w.charge('states',1)
        w.charge('term',len(R))
        if not R:return ((0,0),(0,0))
        parts=split(R,w)
        if len(parts)>1:
            w.charge('filter',len(parts)*len(R))
            tabs=[dp(tuple((v,a) for v,a in R if s&a)) for s in parts]
            return tuple((sum(u for u,h in row),union(h for u,h in row)) for row in zip(*tabs))
        if all(v>0 for v,a in R) or all(v<0 for v,a in R):
            return tuple(sorted(((0,0),(sum(v for v,a in R),union(a for v,a in R)))))
        degree=Counter()
        for v,a in R:
            w.charge("degree",a.bit_count())
            degree.update(bits(a))
        j=max(degree,key=degree.get)
        q=union(b for b in degree if degree[b]==degree[j] and all(b&a for v,a in R if j&a))
        w.charge('group',len(R)*len(degree))
        yes=dp(tuple((v,a) for v,a in R if not a&j))
        no=dp(pack((v,a&~q) for v,a in R))
        paid=sum(v for v,a in R if j&a)
        return tuple(f(no[i],(paid+yes[i][0],yes[i][1]|j)) for i,f in enumerate([min,max]))
    try:return dp(pack([(v,a) for v,a,b in A]+[(-v,a) for v,a,b in B]))
    finally:dp.cache_clear()
def validate():
    rng=Random(17801)
    count=0
    for i in range(128):
        n=rng.randrange(1,11)
        A,B=([ (rng.randrange(1,9),a,a) for a in rng.choices(range(1<<n),k=rng.randrange(12))] for _ in range(2))
        _,_,joint,dup,_=merged(n,A,B)
        d=signed(A,B,Limits())
        gaps=[]
        out=[None]*(n+1)
        for m in range(1<<n):
            count+=1
            a,b=cost(m,A),cost(m,B)
            gaps.append(a-b)
            k=m.bit_count()
            out[k]=combine(out[k],(min(a,b),1,m))
        assert out==joint and (d[0][0],d[1][0])==(min(gaps),max(gaps))
        assert all(gaps[m]==v for v,m in d)
    print('tiny',count,flush=True)
def pairs():
    it=iter(tables())
    for t,n,s,A in it:
        t1,n1,s1,B=next(it)
        assert (t,n,s,s1)==(t1,n1,0,1)
        yield t,n,A,B
def run():
    validate()
    for t,n,A,B in pairs():
        try:
            x,y,j,dup,w=merged(n,A,B)
            assert all(m.bit_count()==k and min(cost(m,A),cost(m,B))==v and 1<=c<=comb(n,k) for k,(v,c,m) in enumerate(j))
            loss=[[v-u for (v,_,_),(u,_,_) in zip(tab,j)] for tab in (x,y)]
            print('joint',t,[(sum(d>0 for d in L),max(L)) for L in loss],sum(d>0 for d in dup[1:]),sum(a[0]==b[0] for a,b in zip(x[1:],y[1:])),max(d.bit_length() for d in dup),w,flush=True)
        except OverflowError as er:print('joint abstain',t,er,flush=True)
        w=Limits()
        try:
            result=signed(A,B,w)
            assert all(cost(m,A)-cost(m,B)==v for v,m in result)
            print("arbitrary",t,[(v,m.bit_count()) for v,m in result],dict(w),flush=True)
        except OverflowError as er:print('arbitrary abstain',t,er,dict(w),flush=True)
if __name__=='__main__':run()
