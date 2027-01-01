from lift import *
from functools import lru_cache
def verify(tag,src):
    H,q,raw=json.loads((src/(tag+'.json')).read_bytes())
    rows={int(i):v for i,v in raw.items()}
    d,matrix,c,r=data(tag)
    assert H==sum(1<<j for j,v in enumerate(matrix[r]) if v==1)
    assert all(not v&~H for v in rows.values())
    @lru_cache(None)
    def implies(y,x):
        if not y or x==1 or x==y:return True
        if y==1 or not x:return False
        i,l,h=d.node[y]
        j,a,b=d.node[x]
        if i<j:a=b=x
        if j<i:l=h=y
        return implies(l,a) and implies(h,b)
    for b,(e,f,p) in zip(matrix,q,strict=True):
        assert e==sum(1<<j for j,y in enumerate(b) if not implies(y,matrix[r][j]))
        assert p==sum(1<<j for j,y in enumerate(b) if y)
        assert f==H&~p
        span={0}
        for v in bits(e):
            span|={x^(rows[v]&f) for x in span}
        assert len(span)==1<<e.bit_count()
    print(tag,c[r],len(rows),sum(v.bit_count() for v in rows.values()),implies.cache_info().currsize)
def tiny():
    rng=Random(9011)
    count=points=0
    for _ in range(300):
        n=rng.randrange(2,8)
        N=rng.randrange(2,8)
        m=[rng.randrange(1<<n) for _ in range(N)]
        g=[[(rng.randrange(N),rng.choice([0]+[s*b.bit_length() for b in bits(mask) for s in [-1,1]])) for _ in range(rng.randrange(5))] for mask in m]
        d=Back(n)
        matrix=d.backward(g,m)
        r=max(range(N),key=lambda i:d.count(matrix[i]))
        H,req,groups=reqs(d,matrix,r)
        rows=design(H,groups,Counter())
        if rows is None:continue
        count+=1
        def trace(x,i):
            z=direct(x,i,g,m)
            return z,x&z
        src=range(1<<n)
        def fill(x):
            z,y=trace(x,r)
            return y|sum(i for i,v in rows.items() if not i&z and (x&v).bit_count()%2)
        pool=set(map(fill,src))
        assert len(pool)==len({trace(x,r) for x in src})
        for i in range(N):
            assert {trace(x,i) for x in pool}=={trace(x,i) for x in src}
        points+=len(pool)
    print('tiny',count,points)
    # Two bits, A reads first, B second. Zero rows collide, parity succeeds.
    assert not ok(2,1,{2:0},Counter()) and ok(2,1,{2:1},Counter())
    # Four bits, each pair of bits required. Four rows cannot suffice.
    assert len({min(x,x^15) for x in range(16) if x.bit_count()==2})==3
if __name__=='__main__':
    for tag in ['604','513','615','402']:verify(tag,Path(sys.argv[1]))
    tiny()
