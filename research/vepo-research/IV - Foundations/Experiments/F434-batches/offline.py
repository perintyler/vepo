from functools import cache
from itertools import product
units=0
def charge(n=1):
    global units
    assert units+n<=750000
    units+=n

@cache
def optimal(mask,r):
    charge()
    k=(mask.bit_count()-1).bit_length()
    if mask.bit_count()<2: return 0
    best=k*mask
    if r>1:
        for q in range(1,k):
            charge()
            best=min(best,q*mask+parts(mask,1<<q,r-1))
    return best

@cache
def parts(mask,slots,r):
    charge()
    if mask.bit_count()<=slots: return 0
    if slots==1: return optimal(mask,r)
    first=mask&-mask
    rest=mask-first
    sub=rest
    best=optimal(mask,r)
    while True:
        charge()
        best=min(best,optimal(first+sub,r)+parts(rest-sub,slots-1,r))
        if not sub: break
        sub=(sub-1)&rest
    return best

def build(b,r):
    cost=0
    def apply(h,s):
        nonlocal cost
        charge()
        if h==0: return s+1
        left=s+1
        for _ in range(min((1<<min(s+1,b.bit_length()))-1,b-s-1)):
            if left==b: break
            left=apply(h-1,left)
        if left>s+1:
            cost+=(s+1)*((1<<(b-s))-(1<<(b-left)))
        return left
    k=s=0
    while s<b:
        s=apply(r-1,s)
        k+=1
    cost+=(k-1).bit_length()*((1<<b)-1)
    return k,cost

@cache
def forest(counts,s,greedy):
    charge()
    if not any(counts): return s
    best=0
    for h,c in enumerate(counts):
        if not c: continue
        for j in (range(1,min(3,s+1)+1) if h and not greedy else [min(3,s+1)]):
            charge()
            nxt=list(counts)
            nxt[h]-=1
            if h: nxt[h-1]+=j
            best=max(best,forest(tuple(nxt),s+(h==0),greedy))
        if greedy: break
    return best

for v in product(range(3),repeat=4):
    for s in range(3):
        assert forest(v,s,True)==forest(v,s,False)
print('forests',3**5,units)
for b in range(2,10):
    row=[]
    source=(1<<b)-1
    for r in range(1,5):
        exact=optimal(source,r)
        k,cost=build(b,r)
        assert exact<=cost<=((k-1).bit_length()+8)*source
        row.append((round(exact/source,5),k,round(cost/source,5)))
    print(b,row,units)
for b in (32,256,1024):
    row=[]
    for r in range(1,5):
        k,cost=build(b,r)
        row.append((k,round(cost/((1<<b)-1),5)))
    print(b,row)
print('charged incl replay',2*units)
