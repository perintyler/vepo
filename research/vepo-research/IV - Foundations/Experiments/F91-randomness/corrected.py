from collections import Counter
from itertools import combinations
reserve=15*1023+12*(66+220+495)
assert reserve+24717+106084<180000
masks=[1+sum(1<<i for i in pair) for pair in combinations(range(1,6),2)]
peaks=Counter()
for k in range(1,11):
    for selected in combinations(masks,k):
        peak=max(sum(((row>>i)^(row>>j))&1 for row in selected)
                 for i,j in combinations(range(6),2))
        assert k==1 or 1<2*peak-k
        peaks[k,peak]+=1
print(peaks)
square={i*i%11 for i in range(1,11)}
H=[[1]*12]+[[1]+[1 if (j-i)%11 in square else -1 for j in range(11)]
             for i in range(11)]
assert all(sum(x*y for x,y in zip(a,b))==0 for a,b in combinations(H,2))
for anchor in range(12):
    peaks=[max(sum(sum(row[i]!=row[anchor] for i in S)==1 for row in H)
               for S in combinations(range(12),k)) for k in range(2,5)]
    print(anchor,peaks)
print(reserve)
