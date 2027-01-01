from itertools import combinations
from collections import deque,Counter
def sep(n,x,y):
    return sum(1<<i for i,(a,b) in enumerate(combinations(range(n),2))
               if (x<=a<y)!=(x<=b<y))
def code(n):
    qs=list(combinations(range(n),2))
    obs={p:sep(n,*p) for p in qs}
    dp={0:0}
    todo=deque([0])
    while todo:
        mask=todo.popleft()
        for v in obs.values():
            if mask|v not in dp:
                dp[mask|v]=dp[mask]+1
                todo.append(mask|v)
    for mask,cost in dp.items():
        remaining=set(range(n))
        faces=[]
        while remaining:
            x=min(remaining)
            face=[x]+[y for y in sorted(remaining) if y>x and obs[x,y]&~mask==0]
            remaining.difference_update(face)
            faces.append(face)
        ans=0
        count=0
        for f in faces:
            if len(f)==1:continue
            f=f+[f[-1]]*(len(f)%2)
            mid=len(f)//2
            for p in zip(f[:mid],f[mid:]):
                ans|=obs[p]
                count+=1
        assert ans==mask and count==cost
        # If all old classes have size >=2 the exact setup plus completion
        # exceeds direct one-wave cost only by the odd-face penalties.
        missing=sum(len(f)==1 for f in faces)
        odd=sum(len(f)>1 and len(f)%2 for f in faces)
        assert 2*(cost+(missing+1)//2)==n+odd+missing%2
    print(n,len(dp),sorted(Counter(dp.values()).items()))
    return len(dp)
units=sum((n**2*5+n*4)*cat+n**4 for n,cat in enumerate((2,5,14,42,132,429),2))
assert units<=750000
for n,cat in enumerate((2,5,14,42,132,429),2):assert code(n)==cat
print("units",units)
