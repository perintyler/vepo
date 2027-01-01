from direct596 import *
from contextlib import redirect_stdout
from io import StringIO
r=Random(596)
w=Work()
with redirect_stdout(StringIO()):
    for j in range(100):
        d=Diagram(5)
        W=[r.randint(1,7) for _ in range(6)]
        def randomroot():
            u=0
            for _ in range(r.randrange(4)):
                k=r.randrange(32)
                u=d.apply(u,d.cube(k,r.randrange(32)&k),True)
            return u
        F={i:randomroot() for i in range(6)}
        H={tuple(bits(r.randrange(1,64))):randomroot() for _ in range(10)}
        P=charge(d,F,H,W,w)
        for s in range(32):
            y=evalset(d,P,s)
            G=evalset(d,F,s)
            Q=evalset(d,H,s)
            def valid(a):return G<=a and all(a.intersection(q) for q in Q)
            assert valid(y)
            sets=[set(bits(i)) for i in range(64)]
            assert sum(W[i] for i in y)==min(sum(W[i] for i in a) for a in sets if valid(a))
print('exhaustive',3200,204800,dict(w))
d=Diagram(2)
a,b=d.literal(1),d.literal(2)
H={(0,1):1,(2,3):1}
P=charge(d,{},H,[1]*4,Work())
assert evalset(d,P,3)=={0,2}
R=[(-1,-2,pay+1,pay+3)]
assert simplify_units([(1,),(2,),(-pay-1,),(-pay-3,)]+R,w) is None
H[(1,3)]=d.apply(a,b)
Q=charge(d,{},H,[1]*4,Work())
for s in range(4):
    y=evalset(d,Q,s)
    assert len(y)==2 and (s<3 or y.intersection([1,3]))
print('tie adversary',evalset(d,Q,3))
