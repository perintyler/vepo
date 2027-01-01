from itertools import combinations
def experiment(n,anchors,partial=None):
    E=list(combinations(range(n),2))
    stars=[sum(1<<k for k,p in enumerate(E) if v in p) for v in range(n)]
    full=(1<<len(E))-1
    query=sum(1<<k for k,(i,j) in enumerate(E) if i<anchors)
    readings={}
    ideals=[sum(1<<k for k,(a,b) in enumerate(E) if a<=t<b) for t in range(n-1)]
    all_h=[(m,s) for m in ideals for s in [0]+stars]
    for x in range(1<<len(E)):
        yes=tuple(i for i,(m,s) in enumerate(all_h) if not (m^x)&~s)
        if yes:readings.setdefault(x&query,set()).add(yes)
    equal=conflict=outside=0
    for x,family in readings.items():
        H=[(m,s) for m,s in all_h if not (m^x)&query&~s]
        masks={s&~query for m,s in H}
        domains={(s&~query,m&~(s|query)) for m,s in H}
        assert (len(family)==1)==(len(domains)==1)
        if anchors>=3:assert (len(masks)==1)==(len(family)==1)
        equal+=len(family)==1
        outside+=len(family)==1 and bool(next(iter(masks)))
        conflict+=len(masks)==1 and len(family)>1
    print(n,anchors,len(readings),equal,outside,conflict)
    return conflict
units=sum((1<<10)*24*5 for _ in range(4))+50000
assert units<=750000
assert experiment(5,2)>0
for a in (1,3,4):experiment(5,a)
print("units",units)
