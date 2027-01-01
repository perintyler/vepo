from main707 import *
from tiny706 import truthset

def binary(n,bad=False):
    x=dict.fromkeys(range(1,3*n+1),False)
    B={(-(2*n+j+1),2*j+1) for j in range(n)}
    F=B|{(2*j+1,2*j+2) for j in range(n)}|{(-(2*j+1),2*n+j+1) for j in range(n)}
    K=[(0,(j+1,TRUE),1) for j in range(2*n)]
    ix=Solver(x,B,F,{},K)
    order=list(range(2*n))
    if bad:order=order[::2]+order[1::2]
    z=Map(order)
    a=z.compile(ix.root)
    assert z.sizes[a[0]]==1<<n
    for k in [0,1,3,(1<<n)-1,Random(707).randrange(1<<n)]:
        m,f=z.select(a,k)
        assert z.rank(a,m)==(k,f)
        assert m.bit_count()==n and all(((m>>(2*i))&3) in (1,2) for i in range(n))
        assert f==n+sum((m>>(2*i))&1 for i in range(n))
    print("wide",n,bad,z.sizes[a[0]],z.live(a),dict(z.w))
def random_sets():
    rng=Random(7070)
    for t in range(250):
        z=Map(range(8))
        a=Z
        sets=set()
        for _ in range(rng.randrange(60)):
            m=rng.randrange(256)
            f=rng.randrange(8)
            a=z.op('min',a,z.singleton(m,f))
            sets.add((m,f))
        b=z.op('reduce',a)
        want={(m,f) for m,f in sets if not any(g<=f and not n&~m and (n!=m or g!=f) for n,g in sets)}
        assert want=={z.select(b,k) for k in range(z.sizes[b[0]])}
    print("sets",250)
def tiny():
    rng=Random(7071)
    V=range(1,6)
    grid=[dict(zip(V,s)) for s in product([False,True],repeat=5)]
    def t():return rng.choice([*V,*(-i for i in V),TRUE,-TRUE])
    total=0
    for _ in range(240):
        x=rng.choice(grid)
        B={r for r in [(t(),t()) for i in V] if valid(x,[r])}
        F=B|{(t(),t()) for i in range(3)}
        K=[(rng.randrange(4),(t(),t()),1) for j in range(10)]
        D={0:K[0][1]}
        want=truthset(x,B,F,D,K,grid)
        m=Map(rng.sample(range(len(K)),len(K)))
        v=m.compile(Solver(x,B,F,D,K).root)
        got={m.select(v,j) for j in range(m.sizes[v[0]])}
        assert want=={(frozenset(ids(a)),f) for a,f in got}
        total+=len(got)
    print('tiny',240,total)
if __name__=='__main__':
    data=[json.loads(l[5:]) for l in Path(__file__).with_name('main.log').read_text().splitlines() if l.startswith('case ')]
    assert len(data)==24
    print("total",sum(d[2] for d in data),sum(d[3] for d in data),sum((Counter(d[4]) for d in data),Counter()))
    random_sets();tiny();binary(10);binary(10,True);binary(100)
