from input import *
from isolates import separate
from weighted import skeleton,floor,collapse
u=separate(graph(range(len(jobs))))
g=graph([i for i in range(len(jobs)) if not u>>i&1])
for w in (9,10,11):
    for t in (5,4):
        val,rows=floor(g,(1,1,t),w)
        print(w,t,val,512+16*t,rows,flush=True)
        if val>512+16*t:quit()
