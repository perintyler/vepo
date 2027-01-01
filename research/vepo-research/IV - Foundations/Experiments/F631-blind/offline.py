from fractions import Fraction as Q
from math import comb
from functools import cache
from itertools import combinations
from collections import defaultdict
units=10000+sum(t*(2*m+r+1)*(m+1)*(r+1) for m in range(1,11) for r in range(4) for d in (1,2,12) for t in range(1,5))+378*84*8+15*15*5*10
assert units<=800000,units
@cache
def best(m,d,r,t):
    n=2*m+d+r
    if not m:return Q(1)
    if t==1:return Q(comb(n-d,2*m),comb(n,2*m))
    def take(b):
        total=Q()
        for i in range(min(b,r)+1):
            for u in range(m+1):
                singles=b-i-2*u
                if not 0<=singles<=m-u:continue
                ways=comb(d+r,i)*comb(m,u)*comb(m-u,singles)*2**singles
                total+=ways*best(m-u-singles,d,r-i,t-1)
        return total/comb(n,b)
    vals=[take(b) for b in range(n-d+1)]
    assert vals[:m+r+1]==sorted(vals[:m+r+1])
    if vals.index(max(vals))<m+r:ties.append((m,d,r,t,vals.index(max(vals))))
    return max(vals)
ties=[]
for m in range(1,11):
    for d in (1,2,12):
        for r in range(4):
            for t in range(1,5):best(m,d,r,t)
print("optimal short opening ties",len(ties),ties[:3])
for n,f,width in [(6,1,2),(9,2,3)]:
    edges=list(combinations(range(n),2))
    truths=[sum(1<<j for j,(a,b) in enumerate(edges) if a<cut<=b) for cut in range(1,n)]
    errors=[(sum(1<<edges.index(e) for e in matching),set().union(*matching))
            for matching in combinations(edges,f) if len(set().union(*matching))==2*f]
    ambiguity=0
    for anchors in combinations(range(n),width):
        mask=sum(1<<j for j,e in enumerate(edges) if set(e)&set(anchors))
        seen={}
        for truth in truths:
            for err,support in errors:
                obs=(truth^err)&mask
                action=tuple(sorted(support-set(anchors))) if f==1 and err&mask else ()
                if obs in seen:
                    old,x=seen[obs]
                    if old!=truth:
                        ambiguity+=1
                        assert f==1 and len(action)==1 and action==x
                else:seen[obs]=truth,action
    print(n,f,width,len(errors),ambiguity)
print("units",units)
