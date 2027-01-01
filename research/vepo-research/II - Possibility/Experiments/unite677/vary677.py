from probe677 import *
a,B=anchor()
m,M=cached()
V,f,d=inputs()
w=Work()
P,N,C,extra=predicates(a,B,m,M,w)
G=P|N|C|f['A']
forced=set()
free=set()
for r in sorted(set().union(*extra)):
    v=model(V,sorted(G),r,[{i for i in V if a.x[i]}],w)
    if v is None:forced.add(r);continue
    assert valid(v,G) and not valid(v,[r]) and compare(a,v,G,w)[-1]
    pinned=signed(d['maps'],labels(v,d['maps']))
    if simplify_units(sorted(G|{r}|pinned),w) is None:free.add(r)
print('forced',sorted(forced),'visible',sorted(free))
print('full',sum(s<=forced for s in extra),'miss',sum(bool(s&free) for s in extra),dict(w))
from itertools import combinations
minimum=[]
for n in range(1,6):
    found=[]
    for chosen in combinations(sorted(free),n):
        if all(s.intersection(chosen) for s in extra):found.append(chosen)
    if found:
        print('short',len(found),found[0]);break
