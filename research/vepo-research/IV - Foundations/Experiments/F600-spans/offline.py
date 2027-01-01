from math import prod
def diagrams(remaining,chosen=()):
    if not remaining:
        yield chosen
        return
    a,*tail=remaining
    for j,b in enumerate(tail):
        yield from diagrams(tail[:j]+tail[j+1:],chosen+((a,b),))
def assess(p):
    b=len(p)
    events=[0]*(2*b)
    for i,(x,y) in enumerate(p):
        events[x]=events[y]=1<<i
    marks=set()
    s=0
    for flag in events:
        s^=flag
        marks.add(s)
    return len(marks)==2*b,tuple(sorted(y-x for x,y in p))
units=sum(prod(range(1,2*b,2))*8*b for b in range(2,7))+30000
assert units<=750000
for b in range(2,7):
    count=full=0
    costs=set()
    for pairs in diagrams(list(range(2*b))):
        count+=1
        valid,key=assess(pairs)
        if valid:
            costs.add(key)
            full+=1
    assert count==prod(range(1,2*b,2))
    best=max(row.count(2) for row in costs)
    assert best==(2*b//3 if b>=3 else 2)
    print(b,count,full,best,min(row for row in costs if row.count(2)==best))
    if b==5:assert (2,2,2,4,5) in costs
example=((0,2),(1,6),(3,5),(4,8),(7,9))
assert assess(example)==(True,(2,2,2,4,5))
print("units",units)
