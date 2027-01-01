from part613 import *
from ordinal_diagram import min_fill
V,C,D,L,N=inputs()
w=Work()
for lim in [12,16,20,25,30,35,40,45,50,60,80,100,120,160,200]:
    Q,A=project(V,C,D,w,True,lim)
    G=defaultdict(set)
    for r in Q:
        s=set(map(abs,r))
        for t in s:G[t].update(s-{t})
    O,H=min_fill(G,w)
    print(lim,max(H),sum(h*h for h in H),sum(h>20 for h in H),sum(h>15 for h in H),len(O),w['left'])
print(dict(w))
