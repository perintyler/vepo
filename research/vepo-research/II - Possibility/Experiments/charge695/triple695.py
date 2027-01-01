from multi695 import *
from itertools import combinations
p,doc=instance()
x=p.witness(p.anchor)
for k in range(4):
    for r in combinations([290,300,301],k):
        z=toggle(x,set(r))
        J=frozenset(labels(z,p.obs)^p.active)
        assert valid(z,p.base)
        assert J==frozenset({290:329,300:339,301:340}[i] for i in r)
        front=ImageFront(z,p.base,p.final,p.callers,p.chunks)
        data=front.effects()
        print('subset',r,len(data),set(data)==predict(p,J,k))
        for (c,d),(u,v) in data.items():
            if (c,d) not in predict(p,J,k):
                print('extra',c,sorted(d-p.paid),sorted(i for i in u if u[i]!=v[i]),sorted(i for i in u if u[i]!=z[i]))
        assert (k<3)==(set(data)==predict(p,J,k))
