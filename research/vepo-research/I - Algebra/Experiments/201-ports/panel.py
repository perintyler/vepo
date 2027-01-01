from input import *
from chunks import Recognizer,plan
from ports import Ports
from residuals import search
from progress import Ideals
n=len(jobs)
print(TIP)
for seq in (tuple(range(n)),search(d).order):
    tree=plan(seq)
    val=Recognizer(d,tree)
    print('validation',max(val.sizes),val.entries)
    for both in [False,True]:
        p=Ports(d,both)
        counts=[]
        budget=2000000
        def walk(t):
            global budget
            if isinstance(t,int):
                s=1<<t
                return s,{p.encode(s,x) for x in (0,s)}
            a,x=walk(t[0])
            b,y=walk(t[1])
            budget-=len(x)*len(y)
            if budget<0:raise OverflowError
            z={p.combine(a,i,b,j) for i in x for j in y}
            z.discard(None)
            counts.append(len(z))
            if both:
                assert len(z)==Ideals(d,p.borders(a|b)[1]).size
            return a|b,z
        walk(tree)
        print(both,max(counts),sum(counts),2000000-budget,flush=True)
