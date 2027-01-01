from math import comb
from functools import cache
from itertools import combinations,permutations,product
from collections import Counter
import sys
print(sys.version)
ct=Counter()
def fixed(n,p,d):
    if not p or not n:return 0
    d=min(d,p-1)
    def tail(k):return sum(comb(p-k,i) for i in range(d-k+1))
    return min(n*k+tail(k) for k in range(d+2))
# trie nodes from subsets, independent greedy and height counts
from collections import defaultdict
for p in range(1,13):
    for d in range(p):
        nodes=[s for i in range(d+1) for s in combinations(range(1,p+1),i)]
        keep=defaultdict(int)
        freq=Counter()
        for s in reversed(nodes):
            assert ct['nodes']<450000
            ct['nodes']+=1
            length=1+keep[s]
            assert length==1+min(d-len(s),p-s[-1] if s else p)
            if s:
                if length>keep[s[:-1]]:
                    freq[keep[s[:-1]]]+=1
                    keep[s[:-1]]=length
                else:freq[length]+=1
            else:freq[length]+=1
        best=n=0
        for j in range(d+1,0,-1):
            for _ in range(freq[j]):
                assert ct['ranks']<450000
                ct['ranks']+=1
                n+=1
                best+=j
                assert best==fixed(n,p,d),(p,d,n,best)
        assert best==len(nodes)
        if p==12:print(p,d,len(nodes),n,fixed(32,p,d),fixed(100,p,d))
print(ct)

