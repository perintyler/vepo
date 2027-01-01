from fix609 import *
w=Work()
rng=Random(609)
for trial in range(180):
    d=Diagram(5)
    M=defaultdict(int)
    for _ in range(22):
        c=tuple(sorted(j*rng.choice([1,-1]) for j in rng.sample(range(1,7),rng.randint(1,4))))
        m=rng.randrange(8)
        u=d.cube(m,rng.randrange(8)&m)
        M[c]=d.apply(u,M[c],True)
    sources=defaultdict(list)
    for c,v in M.items():sources[c].append((v,(c,)))
    order,f=eliminate(d,M,sources,w)
    Y=complete(d,order,defaultdict(int),range(1,7))
    for s in range(32):
        R=[c for c,u in M.items() if next(values(d,[u],s))]
        bit=lambda x,t:bool(x>>(abs(t)-1)&1)==(t>0)
        valid=lambda x:all(any(bit(x,t) for t in c) for c in R)
        bad=next(values(d,[f],s))
        assert bool(bad)==(not any(valid(x) for x in range(64)))
        w.charge('tiny',64)
        if not bad:
            z=sum(1<<(j-1) for j,u in Y.items() if next(values(d,[u],s)))
            assert valid(z)
        else:
            def check(c):
                v=next(o for g,o in sources[c] if next(values(d,[g],s)))
                if len(v)==1:assert c==v[0] and c in R
                else:
                    i,a,b=v
                    assert c==resolvent(a,b,i)
                    check(a)
                    check(b)
            check(())
for a,b,i in [((1,),(-2,),1),((2,),(-1,),1)]:
    try:resolvent(a,b,i)
    except AssertionError:pass
    else:raise AssertionError()
print('tiny',dict(w))
