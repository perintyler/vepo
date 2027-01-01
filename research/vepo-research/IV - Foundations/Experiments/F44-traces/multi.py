from itertools import combinations
from collections import Counter
if not __debug__:raise RuntimeError
work=Counter(prior=70345)
def tick(key,n=1):
    if work.total()+n>190000:raise RuntimeError(work)
    work[key]+=n

# Independently split cube bits and enumerate exact covers by disjoint sorted masks.
cubes={65535}
for i in range(4):
    half=sum(1<<x for x in range(16) if x>>i&1)
    cubes.update([p&side for p in cubes for side in (half,65535^half)])
def covers(rem,k):
    tick("node")
    if k==1:
        if rem in cubes:yield (rem,)
        return
    for part in sorted(cubes):
        if part&-rem&rem and part&rem==part and (part.bit_count()<=rem.bit_count()-k+1):
            for suffix in covers(rem^part,k-1):
                yield (part,)+suffix

def choose(rem,k):
    points=[x for x in range(16) if 1<<x&rem]
    if k==1:return [points[0]]
    if rem in cubes:return [min(points),max(points)]
    for x,y in combinations(points,2):
        tick("pair")
        if any(not rem>>j&1 for j in range(16) if not (x^j)&(y^j)):
            return [x,y]
    raise AssertionError
def trial(parts):
    left=65535
    k=len(parts)
    for _ in range((k+1)//2):
        batch=choose(left,k)
        seen=[next(p for p in parts if p>>x&1) for x in batch]
        tick("call",len(batch))
        assert len(set(seen))==len(batch)
        for part in seen:
            assert left&part==part
            left^=part
            k-=1
    assert not k and not left
sizes=Counter()
for k in range(1,7):
    for p in covers(65535,k):
        sizes[k]+=1
        trial(p)
assert sizes[5]==536
print(sizes,work,work.total())

