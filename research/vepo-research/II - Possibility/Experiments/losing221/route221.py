from project221 import *
def project(A,J):
    d=A.d
    p=Diagram(d.n)
    @cache
    def copy(t):
        if t<2:return t
        i,l,r=d.nodes[t]
        a,b=copy(l),copy(r)
        if J>>(i-1)&1:return p.make(i,a,b)
        return p.apply(a,b,True)
    roots=list(map(copy,A.loss))
    copy.cache_clear()
    r=1
    for h in roots:
        assert not p.supports[h]&~J
        r=p.apply(r,h)
    assert r==0
    return p,roots

def route(p,roots,m):
    asked=0
    for j,u in enumerate(roots):
        while u>=2:
            i,x,y=p.nodes[u]
            b=1<<(i-1)
            asked|=b
            u=y if m&b else x
        if not u:return j,asked
    raise AssertionError()

def saved():
    for line in Path(__file__).with_name('second.log').read_text().splitlines():
        if line.startswith("case"):t=line.split()[1]
        if line.startswith("graph"):yield t,json.loads(line[6:])

if __name__=='__main__':
    for (t,n,g,R,c),(tag,(J,cert))in zip(fixtures(),saved(),strict=True):
        assert t==tag
        print("case",t,flush=True)
        w=Work()
        A=Model(n,g,R,w)
        for D,Z in cert:
            assert D&J and D==union(Z[0]^m for m in Z)
            for j,m in enumerate(Z):
                q=A.batch(m)
                vals=[value(R,x,q)for x in A.B]
                assert vals[j]>min(vals)
        assert not cert or transversal([z[0]for z in cert],w).bit_count()==J.bit_count()
        p,roots=project(A,J)
        rng=Random(221)
        visits=0
        for q in [0,(1<<n)-1,*A.sig.values(),*[rng.getrandbits(n)for _ in range(96)]]:
            j,a=route(p,roots,A.hit(q))
            vals=[value(R,x,q)for x in A.B]
            assert vals[j]==min(vals) and not a&~J
            visits=max(visits,a.bit_count())
        used=set()
        def mark(t):
            if t>1 and t not in used:
                used.add(t)
                for u in p.nodes[t][1:]:mark(u)
        for t0 in roots[:-1]:mark(t0)
        print(t,J.bit_count(),len(cert),len(p.nodes),len(p.ops),len(used),visits,flush=True)
