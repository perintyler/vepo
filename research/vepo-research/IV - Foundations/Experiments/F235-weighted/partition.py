from itertools import combinations
from math import ceil,log2
ops=0
for n in range(1,9):
    for L in range(2,min(8,2*n)+1):
        for A in combinations(range(2*n),n):
            assert ops<155000
            ops+=1
            i=j=0
            for start in range(0,2*n,L):
                w=min(2*n-start,L)
                lo=max(0,w-(n-j))
                hi=min(w,n-i)
                steps=0
                while lo<hi:
                    steps+=1
                    mid=(lo+hi+1)//2
                    # Is A[mid] earlier than B[w-mid+1] within the suffix?
                    assert 1<=mid<=n-i and 1<=w-mid+1<=n-j
                    pos=A[i+mid-1]-start+1
                    if pos<=w:lo=mid
                    else:hi=mid-1
                assert steps<=ceil(log2(w+1))
                assert i+lo==sum(x<start+w for x in A)
                for a in range(1,lo+1):
                    for b in range(1,w-lo+1):
                        assert abs((n+3-i-a+j+b)-(n-i+j))<=w+3
                i+=lo
                j+=w-lo
            assert i==j==n
print('partitions',ops)
