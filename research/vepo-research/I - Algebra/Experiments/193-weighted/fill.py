from input import *
from isolates import separate
from triangulated import skeleton,floor
u=separate(graph(range(len(jobs))))
g=graph([i for i in range(len(jobs)) if not u>>i&1])
for w in (6,7,8,9,10):
    steps=skeleton(g,w)
    print(w,sum((s&g[i]).bit_count() for i,s in steps),sum(3**s.bit_count() for _,s in steps),flush=True)
for w in (7,8):
    for weights in [(1,1,1),(1,1,3)]:
        print(w,weights,floor(g,weights,w),flush=True)
