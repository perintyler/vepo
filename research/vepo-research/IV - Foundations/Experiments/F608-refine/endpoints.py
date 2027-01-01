from itertools import combinations
from collections import deque,Counter
def sep(n,x,y):
    return sum(1<<i for i,(a,b) in enumerate(combinations(range(n),2))
               if (x<=a<y)!=(x<=b<y))
def run(n,cat):
    qs=list(combinations(range(n),2))
    bits={p:1<<i for i,p in enumerate(qs)}
    obs={p:sep(n,*p) for p in qs}
    def distances(source):
        dp={source:0}
        todo=deque([source])
        while todo:
            mask=todo.popleft()
            for v in obs.values():
                if mask|v not in dp:
                    dp[mask|v]=dp[mask]+1
                    todo.append(mask|v)
        return dp
    atlas=distances(0)
    assert len(atlas)==cat
    groups={}
    for target in atlas:
        remainder=set(range(n))
        groups[target]=[]
        while remainder:
            x=min(remainder)
            f=[x]+[y for y in sorted(remainder) if y>x and obs[x,y]&~target==0]
            remainder.difference_update(f)
            groups[target].append(f)
    count=0
    excess=0
    for source in atlas:
        rep=[]
        for i in range(n):
            rep.append(next((j for j in range(i) if not source & bits[j,i]),i))
        for target,opt in distances(source).items():
            count+=1
            total=0
            mask=source
            for f in groups[target]:
                labels=[rep[(i-1)%n] for i in f] # gaps BEFORE their indices
                kept=[j for j,x in enumerate(labels) if labels.count(x)>1]
                cuts=[f[kept[i-1]] for i,j in enumerate(kept) if labels[j]==labels[kept[i-1]]]
                if not cuts:continue
                cuts.sort()
                cuts+=cuts[-1:]*(len(cuts)%2)
                mid=len(cuts)//2
                total+=mid
                for pair in zip(cuts[:mid],cuts[mid:]):mask|=obs[pair]
            assert mask==target and total==opt
            excess=max(excess,atlas[source]+total-atlas[target])
    print("n",n,"pairs",count,"max staged overhead",excess)
    return count
cases=[(2,2,3),(3,5,12),(4,14,55),(5,42,273),(6,132,1428)]
units=sum((s+c)*n*n+4*c*n*n+n**4+s*(5*n*n) for n,s,c in cases)
assert 3*units<=1500000,units
for n,s,c in cases:assert run(n,s)==c
print("units",units)
