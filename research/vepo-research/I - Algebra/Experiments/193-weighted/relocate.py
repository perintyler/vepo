from input import *
from isolates import separate,allocate
G=graph(range(len(jobs)))
u=separate(G)
g=graph([i for i in range(len(jobs)) if not u>>i&1])
for k in (0,1):
    groups={}
    for i,x in enumerate(g):
        groups.setdefault(x|k<<i,[]).append(i)
    print(len(groups),sorted([v for v in groups.values() if len(v)>1],key=len,reverse=True)[:20])
for r in ([0,0,4],[0,1,3],[0,2,2]):
    try:print(r,allocate(G,8,r,150000))
    except OverflowError:print(r,'cutoff')
