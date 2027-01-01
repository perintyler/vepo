from order600 import *
def separator(dag,F,S,w):
    scopes=[set(bits(dag.supports[u])) for u in F]
    G={i:set().union(*(T for T in scopes if i in T))-{i} for i in bits(S)}
    w.charge('graph',sum(len(T)**2 for T in scopes))
    def dfs(left):
        if not left:return []
        w.charge('dfs',len(left)**2)
        top=max(left,key=lambda i:(len(G[i]&left),-i))
        left.remove(top)
        parts=[]
        while left:
            q=[min(left)]
            left.remove(q[0])
            for i in q:
                add=G[i]&left
                left-=add
                q.extend(add)
            parts.append(q)
        return [top]+[i for q in sorted(parts,key=len) for i in dfs(set(q))]
    return dfs(set(G))
def compile_all(dag,Q,w):
    roots=[]
    for S,F in factors(dag,Q):
        O=separator(dag,F,S,w)
        d,R=reorder(dag,F,O)
        w.charge('boolean',len(d.nodes),150000)
        w.charge('apply',len(d.ops),400000)
        k=Work()
        a=Layer(d,k)
        z,v=a.build(R)
        for key,t in k.items():
            if key in ('width','peak'):w[key]=max(w[key],t)
            else:w.charge(key,t,200000)
        roots.append((O,a.nodes,z,v))
    return roots
def optimize(roots,reward,required,w):
    assert min(reward)>=0
    mask=(1<<len(reward))-1
    value=-sum(reward)
    for O,N,z,v in roots:
        dp=[(0,0)]
        for i,l,h,d in N[1:]:
            j=O[i-1]
            a,x=dp[l]
            b,y=dp[h]
            dp.append((b+d,y) if required>>j&1 or b+d<=a+reward[j] else (a+reward[j],x|1<<j))
        value+=z+dp[v][0]
        mask^=dp[v][1]
        w.charge('queries',len(N))
    return value,mask
def direct(dag,Q,x):
    val=[0,1]
    for i,l,h in dag.nodes[2:]:val.append(val[h] if x>>(i-1)&1 else val[l])
    return sum(w for u,w in Q.items() if val[u])
def baseline(dag,Q,reward,required,w):
    original=(1<<len(reward))-1
    @cache
    def rec(q):
        w.charge('states',1,200000)
        w.charge('cells',len(q),400000)
        if not q:return 0
        L=factors(dag,dict(q))
        w.charge('split',len(q)**2)
        if len(L)>1:return sum(rec(tuple(sorted(F.items()))) for S,F in L)
        S,F=L[0]
        counts=Counter()
        for u in F:
            w.charge('select',dag.supports[u].bit_count())
            counts.update(bits(dag.supports[u]))
        j=max(counts,key=counts.get)
        def side(t):
            R=Counter()
            for u,a in q:R[restrict(u,j,t)]+=a
            r=tuple(sorted((u,a) for u,a in R.items() if u>=2 and a))
            return rec(r)+R[1]+(0 if t else reward[j])
        hi=side(1)
        if required>>j&1:return hi
        return min(hi,side(0))
    @cache
    def restrict(u,j,t):
        w.charge('cofactor',1,180000)
        if dag.supports[u]>>j&1:
            i,l,h=dag.nodes[u]
            if i==j+1:return h if t else l
            return dag.make(i,restrict(l,j,t),restrict(h,j,t))
        return u
    try:return rec(tuple(sorted(Q.items())))-sum(reward)
    finally:
        rec.cache_clear()
        restrict.cache_clear()

def main():
    p,D,dag,b,Q,ix=read()
    w=Work()
    roots=compile_all(dag,Q,w)
    print('compile',len(roots),dict(w))
    assert b+sum(z for O,N,z,v in roots)==ix.loss
    rng=Random(600)
    V=[p.chunks[j][4]*p.a.total for j in D]
    test=[(V,0),([0]*len(D),0),([2*v for v in V],1<<D.index(924))]
    test+=[([v*rng.randrange(6) for v in V],rng.getrandbits(len(V))&rng.getrandbits(len(V))) for _ in range(30)]
    checks=Work()
    for i,(r,m) in enumerate(test):
        val,x=optimize(roots,r,m,w)
        y=direct(dag,Q,x)
        assert x&m==m and val==y-sum(r[j] for j in bits(x))
        if i<3:print('objective',i,(val+b)/p.a.total,(y+b)/p.a.total,x.bit_count())
        k=Work()
        try:
            assert val==baseline(dag,Q,r,m,k)
        finally:
            if not i:print('first',dict(k))
        for key,n in k.items():checks.charge(key,n)
    print('oracle',len(test),dict(checks),len(dag.nodes),dict(w))
if __name__=='__main__':main()
