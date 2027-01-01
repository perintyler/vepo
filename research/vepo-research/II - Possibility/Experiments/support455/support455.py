from look454 import *
from spelling_roots import polynomial,retain
from select449 import subtract
from types import SimpleNamespace
from functools import reduce
from operator import or_

def live(t,R,L):
    assert all(sum(bool((t.sample|t.fixed)&p) for p in col.values())>=2 for col in t.columns)
    assert t.fixed
    choices=[]
    for k in range(3):
        F=[[(m,{x:v[k] for x,v in tab.items()}) for m,tab in row] for row in R]
        keep=retain(SimpleNamespace(n=t.n,roots=F),L) if k<2 else choices[0].keys()
        choices.append({i:polynomial(F[i],L) for i in keep})
    return choices

def info(t,R,L):
    P,O,H=live(t,R,L)
    upper=ceiling(R)
    base=P[min(P)]
    support=lambda p:reduce(or_,p,0).bit_count()
    diff=[subtract(p,base) for family in (P,O,H) for p in family.values()]
    print(t.n,t.optional.bit_count(),list(P),list(O),[(i,upper[i],support(subtract(H[i],P[i]))) for i in P if upper[i]],support(set().union(*diff)),sum(map(len,diff)),flush=True)
    return max(upper[i] for i in P)

def solve(solver):
    (a,_),(b,B)=acquire(sys.argv[1])
    L,W,V=Work(),Work(),Work()
    total=0
    try:
        for n in sorted(a.keys()|b.keys()):
            t=Dictionary(n,a[n],b[n],B[n],W)
            R=Horizon(t,L).curves()
            if max(ceiling(R)):total+=solver(t,R,V)
        print("maximum/sum",total)
    finally:print(dict(W),dict(L),dict(V))

if __name__=="__main__":solve(info)
