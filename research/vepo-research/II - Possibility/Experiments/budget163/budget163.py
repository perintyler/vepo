from workload_geometry import *
from products import bits
from order_blocks import Work
from math import gcd
from pathlib import Path
import json
E=Path(__file__).parent
data=json.loads((E.parent/'compiler160'/'compiled.json').read_bytes())
def vertices(L,w):
    forms={tuple(v) for row in L for v in row}
    lines=set(AXES)
    for a,b in combinations(sorted(forms),2):
        x=difference(a,b)
        lines.add(tuple(u//gcd(*x) for u in x))
    pts=set()
    for a,b in combinations(sorted(lines),2):
        w.charge('pairs',1)
        p=intersection(a,b)
        if p:
            pts.add(tuple(x//gcd(*p) for x in p))
            assert len(pts)<=200000
    return pts
def table(L,w):
    n=len(L)
    w.charge('masks',1<<n,2000000)
    size=1<<n
    best=[(-1,None)]*size
    pts=vertices(L,w)
    w['vertices']=len(pts)
    w.charge('linear',len(pts)*sum(map(len,L)))
    for p in pts:
        scores=[max(dot(p,z) for z in row) for row in L]
        base=min(scores)
        mask=0
        for i in sorted(range(n),key=scores.__getitem__,reverse=True):
            mask|=1<<i
            best[mask]=max(best[mask],(Fraction(scores[i]-base,sum(p)),p))
    w['occupied']=sum(v>=0 for v,p in best)
    for j in bits(size-1):
        w.charge('zeta',size//2)
        for i in range(size):
            if not i&j:best[i]=max(best[i],best[i|j])
    return best
def report(t,P):
    L=[row['peaks'] for row in P['paths']]
    n=len(L)
    w=Work()
    B=table(L,w)
    gap=[x for x,p in B]
    opt=[0]+[min(gap[i] for i in range(1,1<<n) if i.bit_count()==k) for k in range(1,n+1)]
    m=opt.index(0,1)
    assert opt[1]==Fraction(*P['regret']) and m==len(P['menu'])
    nested={0:1}
    regret=[0]*(1<<n)
    for i in range(1,1<<n):
        regret[i]=max(gap[i]-opt[i.bit_count()],min(regret[i^j] for j in bits(i)))
        if gap[i]==opt[i.bit_count()]:nested[i]=sum(nested.get(i^j,0) for j in bits(i))
    greedy=1<<P['robust']
    print(t,dict(w),'nested',nested.get((1<<n)-1,0),str(regret[-1]))
    for k in range(1,m+1):
        if k>1:greedy=min((greedy|b for b in bits(((1<<n)-1)^greedy)),key=gap.__getitem__)
        win=[i for i in range(1,1<<n) if i.bit_count()==k and gap[i]==opt[k]]
        print(k,str(opt[k]),len(win),win[0],B[win[0]][1],str(gap[greedy]),greedy)
if __name__=='__main__':
    for t,r in data.items():report(t,r['plan'])
