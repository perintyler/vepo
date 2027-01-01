from functools import cache
from itertools import product
from collections import Counter
C=Counter()
for k in range(2,5):
    valid=(1<<k)-1
    @cache
    def oracle(state):
        C['states']+=1
        assert C['states']<=200000
        common=valid
        for mask in state:common &= mask
        if not common or all(mask==common and mask.bit_count()==1 for mask in state):return 0
        best=100
        for i,m in enumerate(state):
            if i and m==state[i-1]:continue
            h=(m-1)&m
            while h>m-h:
                def part(mask):return oracle(tuple(sorted(state[:i]+(mask,)+state[i+1:])))
                C['nodes']+=1
                best=min(best,1+max(part(h),part(m-h)))
                h=(h-1)&m
        assert best<100
        return best
    for m in range(2,5):
        for invalid in product(range(2),repeat=m):
            answer=oracle(tuple(sorted((valid|(x<<k)) for x in invalid)))
            assert answer==(k+int(all(invalid))-1).bit_length()+m-1
            C['trials']+=1
    print(k,C)
