from look454 import *
from probe405 import learn,walk
from collections import Counter
(a,_),(b,B)=acquire(sys.argv[1])
L,W=Work(),Work()
r=Random(454)
for n in sorted(a.keys()|b.keys()):
    t=Dictionary(n,a[n],b[n],B[n],W)
    rows=Horizon(t,L).curves()
    if max(ceiling(rows)):
        masks=[t.old,t.new]+[t.fixed|(r.getrandbits(t.optional.bit_length())&t.optional) for _ in range(256)]
        if n==10:
            for d in masks[:2]+[max(masks,key=lambda d:gap(t,rows,d,L))]:
                tree=learn(tuple(s for s in t.words if t.index[s]&d),B[n],2,Q:=Counter())
                realized=sum(w*walk(tree,s)[0] for s,w in B[n].items())
                z=t.replay(d)
                assert realized-z==gap(t,rows,d,L)
                print(n,hex(d),realized,z,realized-z,dict(Q))
print(dict(W),dict(L))
