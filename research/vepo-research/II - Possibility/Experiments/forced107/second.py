from prove import *
from trace_index import revealed
t=Router(2,{b'main':0,b'side':1},[[(1,1)],[]],[1,2],{2:1},False)
t.g,t.m=[[(1,1)],[]],[1,2]
assert not witness(t,2,Counter()) and t.anchor(2)==3
for tag in ['513','615']:
    t=Groups(tag)
    U=(1<<t.d.n)-1
    rng=Random(10702)
    w=Counter()
    wit=None
    for x in [0,U]+[rng.getrandbits(t.d.n) for j in range(94)]:
        if t.d.visits>=7500000:break
        y=t.anchor(t.route(b'main',x))
        z=y^(U^revealed(t.d,t.primary_reads,y))
        wit=witness(t,z,w)
        if wit:break
    print(tag,wit,w,t.d.visits,flush=True)
