from collections import Counter
from math import gcd
from slab import normals
work=Counter()
def blank(m,n):
    return {(u,v):(min(0,v*n),u*m+max(0,v*n),frozenset()) for u,v in sorted(normals)}
def add(prev,t):
    op,c,a,b,yes=t
    f=gcd(a,b)*(1 if (a or b)>0 else -1)
    key=a//f,b//f
    lo,hi,holes=prev[key]
    if op==0:
        if c%f:
            if yes:return None
        elif yes:
            lo=max(lo,-c//f)
            hi=min(hi,-c//f)
        elif lo<=-c//f<=hi:holes=holes|{-c//f}
    else:
        if op==-1:c+=1
        if op==2:yes=not yes
        if not yes:f,c=-f,1-c
        if f>0:hi=min(hi,-c//f)
        else:lo=max(lo,-(c//f))
    if lo>hi:return None
    out=prev.copy()
    out[key]=lo,hi,holes
    return out

def parity(domain,r):
    work['parity']+=1
    a,b,_=domain[1,0]
    left,right=(a-r+1)//2,(b-r)//2
    lower=[];upper=[]
    for (u,v),(l,h,_) in domain.items():
        if not v:continue
        p=-2*u//v
        if v<0:l,h=h,l
        lower.append((p,-((u*r-l)//v)))
        upper.append((p,(h-u*r)//v))
    for p,q in lower:
        for s,t in upper:
            work['pair']+=1
            if p>s:right=min(right,(t-q)//(p-s))
            elif p<s:left=max(left,-((q-t)//(p-s)))
            elif q>t:return
            if left>right:return
    return 2*left+r,max(p*left+q for p,q in lower)
def solve(domain):
    todo=[domain]
    while todo:
        d=todo.pop()
        work['solver']+=1
        assert work['solver']<=1000000
        if d is None:continue
        p=parity(d,0) or parity(d,1)
        if p is None:continue
        x,y=p
        for (u,v),(l,h,holes) in d.items():
            w=u*x+v*y
            assert l<=w<=h
            if w in holes:
                work['split']+=1
                if w<h:todo.append({**d,(u,v):(w+1,h,holes)})
                if l<w:todo.append({**d,(u,v):(l,w-1,holes)})
                break
        else:return p

