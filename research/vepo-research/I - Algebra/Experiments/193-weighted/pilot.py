from input import *
from isolates import separate
from initial import skeleton,floor
u=separate(graph(range(len(jobs))))
g=graph([i for i in range(len(jobs)) if not u>>i&1])
for w in (5,7):
    steps=skeleton(g,w)
    print(w,sum(s.bit_count() for _,s in steps),sum(3**s.bit_count() for _,s in steps),flush=True)
    for weights in [(1,1,1),(1,1,6),(1,2,4),(1,3,3)]:
        print(weights,floor(g,weights,w),flush=True)
