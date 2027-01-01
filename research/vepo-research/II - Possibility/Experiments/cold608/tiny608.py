from batch608 import *
d=Diagram(1)
rows=[(i,j) for i in [1,-1] for j in [2,-2]]
w=Work()
K=residual(d,defaultdict(int),{},rows,w)
assert len(K)==4 and () not in K
assert simplify_units(rows,w) is not None
assert all(simplify_units(rows+[(i,)],w) is None for i in [1,-1])
rng=Random(608)
for _ in range(80):
    d=Diagram(4)
    R=defaultdict(int,{TRUE:1})
    for j in range(1,6):
        x,y=rng.sample(range(1,5),2)
        R[j]=d.apply(d.literal(x),d.literal(y))
        R[-j]=d.apply(d.literal(-x),d.literal(y))
    P={i:d.literal(rng.randint(1,4)) for i in range(3)}
    rows=[tuple(j*rng.choice([1,-1]) for j in rng.sample(range(1,6),3))+(pay+rng.randrange(3),) for _ in range(10)]
    M=residual(d,R,P,rows,w)
    for s in range(16):
        active=[c for c,u in M.items() if next(values(d,[u],s))]
        for x in range(32):
            w.charge('tiny',1)
            def truth(t):return bool(x>>(abs(t)-1)&1)==(t>0)
            def true(t):
                if t>=pay:return next(values(d,[P[t-pay]],s))
                if next(values(d,[R[t]],s)):return True
                if next(values(d,[R[-t]],s)):return False
                return truth(t)
            assert all(any(map(truth,c)) for c in active)==all(any(map(true,c)) for c in rows)
print('tiny',dict(w))
