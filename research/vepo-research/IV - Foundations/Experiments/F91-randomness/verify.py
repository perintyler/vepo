from itertools import combinations, combinations_with_replacement
from collections import Counter

used=0
def reserve(count):
    global used
    assert used+count<=180000
    used+=count

def batches(k,rep=1):
    return [sum(((i&j).bit_count()%2)<<p for p,j in enumerate(
             j for j in range(k) for _ in range(rep))) for i in range(1,k)]
def profile(k,rep=1,flips=0):
    n=k*rep
    reserve(1<<n)
    masks=[a^(((1<<n)-1) if (flips>>i)&1 else 0)
           for i,a in enumerate(batches(k,rep))]
    worst=[0]*(n+1)
    for s in range(1<<n):
        cnt=s.bit_count()
        if cnt<2: continue
        hits=sum((s&a).bit_count()==1 for a in masks)
        worst[cnt]=max(worst[cnt],hits)
    return worst

for k in (4,8):
    counts=Counter()
    for flips in range(1<<(k-1)):
        w=profile(k,flips=flips)
        assert w[2]==k//2 and max(w[5:],default=0)<=k//2
        counts[tuple(i for i,v in enumerate(w) if v>k//2)]+=1
        if flips==0: assert max(w)==k//2
        if flips==(1<<(k-1))-1: assert w[3]>k//2
    print(k,counts)
for k,rep in ((2,4),(4,3),(8,2)):
    w=profile(k,rep)
    assert max(w)==k//2
    print('replicated',k,rep,w)
masks=[1+sum(1<<i for i in pair) for pair in combinations(range(1,6),2)]
counts=Counter()
for selected in combinations_with_replacement(masks,3):
    reserve(15)
    peak=max(sum(((row>>i)^(row>>j))&1 for row in selected)
             for i,j in combinations(range(6),2))
    assert max(Counter(selected).values())<=2*peak-3
    counts[peak]+=1
print('three draws peak',counts)
print('charged',used)
