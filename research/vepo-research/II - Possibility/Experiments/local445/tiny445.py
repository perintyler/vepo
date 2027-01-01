from local445 import *
from itertools import product
from random import Random
r=Random(445)
L=Work()
tot=0
for _ in range(50):
    x=[b'a',b'bb',b'c']
    rows={n:((0,n),(n,0)) for n in [1,2,3]}
    X=[r.randrange(6) for i in range(4)]
    Y=[r.randrange(6) for i in range(4)]
    data=[((rows,u,v),0) for u,v in zip(X,Y)]
    parts=segments(x,data)
    assert len(parts)==6
    C=pairedcuts(data,parts,X,Y,L)
    for g in range(8):
        sel={n for n in rows if (g>>(n-1))&1}
        def ok(choices):
            return all(sum(p[e] for p,(_,_,i,j) in zip(choices,parts) if i<=k<j)<=limit[k] for e,limit in enumerate([X,Y]) for k in range(4))
        valid=any(ok(c) for c in product(*[H if n not in sel else Z for n,H,i,j in parts]))
        if valid:
            assert forces(parts,X,Y)<=sel
            assert all(sum(c.get(n,0) for n in sel)>=z for _,c,z in C)
        assert valid or min(verify(parts,X,Y,sel,L))<0
        tot+=1
print(tot,dict(L))
h=((0,2),(2,0))
assert forces([(4,h,0,2)],[0,2],[2,0])=={4}
