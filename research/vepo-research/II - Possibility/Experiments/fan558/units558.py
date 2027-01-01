from fan558 import *
from collections import Counter
p,R=build()
n=p.a.total
J=[i for i,(u,v) in enumerate(zip(*[r.target for r in R])) if u==v]
assert len(J)==201
w=Work()
pins,rows=simplify_units(p.a.clauses,w)
pins.add(TRUE)
left=set()
for i in J:
    _,_,r,g,b,v=p.chunks[i]
    assert R[0].target[i] and v==n
    left.update({r,g}-pins)
print('open',len(left),left)
for i in sorted(left):
    print('literal',i,simplify_units(p.a.clauses+[(-i,)],w) is None)
print(dict(w))
L=sum(b for j,(*_,b,v) in enumerate(p.chunks) if j not in J)
for r in R:
    print('start',r.side,r.lines[0][2],L)
    for j,(t,a,b,z) in enumerate(r.lines):
        if j and b*2<=L<=r.lines[j-1][2]*2:
            print('half',j,float(t),r.lines[j-1][2],b,L//2,'changed',(z^r.lines[j-1][3]).bit_count())
            print('steps',[p.chunks[i][4] for i in bits(z^r.lines[j-1][3])][:40])
