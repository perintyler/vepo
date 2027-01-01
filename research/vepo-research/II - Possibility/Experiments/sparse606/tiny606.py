from sparse606 import *
rng=Random(606)
w=Work()
for _ in range(100):
    d=Diagram(6)
    Q={}
    for i in range(14):
        m=rng.randrange(64)
        Q[d.cube(m,m&rng.randrange(64))]=rng.randint(-5,8)
    c,F=expand(d,Q,w)
    verify(d,Q,c,F,w)
    B=rng.randrange(64)
    for x,G in slices(F,B,w):
        r=c+sum(a for m,a in F.items() if m&x)
        for t in range(64):
            if t&B:continue
            w.charge('tiny',1)
            assert r+sum(a for m,a in G.items() if m&t)==direct(d,Q,x|t)
d=Diagram(3)
Q={d.cube(m,m):1 for m in [1,2,4]}|{d.cube(7,7):-1}
c,F=expand(d,Q,w)
assert F=={3:1,5:1,6:1,7:-1}
assert all(all(a>0 for a in G.values()) for x,G in slices(F,1,w))
print('tiny',dict(w))
d=Diagram(16)
w=Work()
c,F=expand(d,{d.cube(65535,65535):1},w)
assert len(F)==65535
print('adversary',len(d.nodes),len(F),dict(w))
