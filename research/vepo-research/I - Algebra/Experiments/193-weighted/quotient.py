from input import *
from isolates import separate
from weighted import skeleton,floor,collapse
u=separate(graph(range(len(jobs))))
g=graph([i for i in range(len(jobs)) if not u>>i&1])
q,m=collapse(g)
for w in (7,8,9,10,11,12,16,32):
    steps=skeleton(q,w)
    print(w,max(s.bit_count() for _,s in steps),sum((s&q[i]).bit_count() for i,s in steps),sum(3**s.bit_count() for _,s in steps),flush=True)
for w in (8,9):
    for weights in [(1,1,1),(1,1,3)]:
        print(w,weights,floor(g,weights,w),flush=True)
