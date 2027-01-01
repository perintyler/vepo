from part613 import *
from ordinal_diagram import min_fill
V,C,D,L,N=inputs()
G={i:set() for i in V}
for r in C+list(D.values()):
    s=set(map(abs,r))-{TRUE}
    for t in s:G[t].update(s-{t})
w=Work()
O,H=min_fill(G,w)
print('width',max(H),Counter(H),dict(w))
