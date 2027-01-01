from observer351 import *
from source import fetch
from pathlib import Path
from item_family import segments,relation
from visit_proof import components,implications
from order_blocks import Work
import sys,json
def load(cache):
    root=Path(__file__).parent.parent
    hist=(root/'midpoint174'/'history.txt').read_text().splitlines()
    ix=json.loads((root/'obligations11'/'sources.json').read_bytes())
    return [fetch(ix,cache,hist[i])for i in [16,8,0]]
def observer(A,B,w):
    names=modules(A)|modules(B)
    assert len(names)==len(set(names.values()))
    a,left,f,_,_=info(A,names,w)
    b,right,g,_,_=info(B,names,w)
    unique={n for n in a.keys()|b.keys()if len(a[n])<=1 and len(b[n])<=1}
    allowed={}
    for key in left|right:
        n=key[0]
        if n in unique and (key not in left or a[n]) and (key not in right or b[n]):
            allowed[key]=set((a[n]if key in left else [])+(b[n]if key in right else []))
    print("fixed",len(unique),len(left|right),len(allowed),len(f|g),len(names))
    def check(state):
        d,u,h,t,m=info(state,names,w)
        return (len(u-(left|right)),sum(len(d[n])>1 for n in unique),
                sum(len(d[k[0]])!=1 or d[k[0]][0]not in allowed[k]for k in u&allowed.keys()),
                len(h-(f|g)),sum(z[2]not in t for z in h),sum(names.get(n)!=p for n,p in t.items()),m)
    return check
def structure(A,B,w):
    P,V,S=segments(A,B,w)
    C=relation(A,B,P,S,w)
    H=components(implications(range(1,len(V)+1),C,w),w)
    Q,=[set(r)for r in H if len({V[i-1]for i in r})==8]
    return P,V,S,C,Q
if __name__=='__main__':
    A,M,B=load(sys.argv[1])
    w=Work()
    check=observer(A,B,w)
    for name,d in zip("AMB",(A,M,B)):
        z=check(d)
        print(name,z)
        if name!='M':assert not any(z)
    P,V,S,C,Q=structure(A,B,w)
    for j,row in enumerate(S):
        groups=[(g,len(b),b.count(b'\n'))for g,b in row if abs(g)in Q]
        if groups:print("path",j,P[j],groups)
    c0=[c for c in C if all(abs(x)in Q for x in c)]
    print("internal",len(c0),c0)
    print("mixed",sum(any(abs(x)in Q for x in c)for c in C)-len(c0),w)
