from math import isqrt,ceil
from collections import Counter
used=0
def build(q,h,s):
    m=(q-1)*h
    k=isqrt(m)+1
    records=[]
    reads=[]
    def add(R):
        records.append(tuple(R))
        return len(records)-1
    for start in range(0,m,k):
        base=[add(range(i,min(i+h,start))) for i in range(0,start,h)]
        for end in range(start+1,min(m,start+k)+1):
            reads.append(base+[add(range(start,end))])
    lanes=[[] for _ in range(q)]
    for i in range(m):
        lanes[(i%h+1+i//h)%q].append(i)
    tops=[None]*q
    for j in range(s):
        i=j%q
        lanes[i].append(m+j)
        tops[i]=None
        for l in range(q):
            if tops[l] is None and lanes[l]:tops[l]=add(lanes[l])
        reads.append([r for r in tops if r is not None])
    return records,reads
for q,h in [(2,6),(2,20),(2,100),(2,250),(3,12),(3,120),(4,80),(8,26)]:
    for s in [h//2,h]:
        m=(q-1)*h
        k=isqrt(m)+1
        n=m+s
        assert used+n*n+n*40<500000
        records,reads=build(q,h,s)
        used+=sum(map(len,records))+n*(n+1)//2
        assert used<500000
        assert len(reads)==n
        for j,C in enumerate(reads):
            assert len(C)<=q and sorted(i for r in C for i in records[r])==list(range(j+1))
        assert all(len(R)==len({i%h for i in R}) for R in records)
        u=max(Counter(i for R in records for i in R).values())
        assert ceil(s/q)<=u<=ceil(s/q)+1+k+ceil(m/k)
        print(q,h,s,n,ceil(s/q),u,'vs interval',s)
print('units',used)
