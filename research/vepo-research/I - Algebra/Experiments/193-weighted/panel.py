from input import *
from isolates import separate
from weighted import skeleton,floor,collapse
u=separate(graph(range(len(jobs))))
g=graph([i for i in range(len(jobs)) if not u>>i&1])
from reviewer import verify
q,m=collapse(g)
print(TIP,len(g),len(q),sum(m))
caps=[(256,256,16),(256,128,32),(256,64,64),(128,128,64)]
excluded=set()
for w,t in ((8,1),(10,5)):
    weights=(1,1,t)
    steps=skeleton(q,w)
    z,rows=floor(g,weights,w)
    y=verify(g,steps,weights)
    prices=[a+b+t*c for a,b,c in caps]
    print(w,t,z,y,rows,prices,flush=True)
    assert z==y
    excluded.update(c for c,p in zip(caps,prices) if z>p)
assert excluded==set(caps)
