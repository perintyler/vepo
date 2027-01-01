from input import *
from brackets import Prices,optimize
from chunks import Recognizer,plan
from ports import Ports
from residuals import search
n=len(jobs)
print(TIP)
def actual(t,j):
    if not j:
        a=Recognizer(d,t)
        return a.entries,max(a.sizes)
    p=Ports(d,j==2)
    def walk(t):
        if isinstance(t,int):
            s=1<<t
            z={p.encode(s,x) for x in [0,s]}
            return s,z,0,len(z)
        a,x,l,h=walk(t[0])
        b,y,r,k=walk(t[1])
        z={p.combine(a,i,b,j) for i in x for j in y}
        z.discard(None)
        return a|b,z,l+r+len(x)*len(y),max(len(z),h,k)
    return walk(t)[2:]
for order in [tuple(range(n)),search(d).order]:
    p=Prices(d)
    trees=[plan(order)]
    for j in range(3):
        z,st,ct=optimize(order,8,lambda s:p(s)[j])
        assert actual(z.tree,j)==(z.entries,z.peak)
        trees.append(z.tree)
    print(st,ct,len(p.cache),p.used,flush=True)
    for tree in trees:print([actual(tree,k) for k in range(3)],flush=True)
