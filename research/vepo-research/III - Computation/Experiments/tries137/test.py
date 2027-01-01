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
def solve(p,d,N):
    perms=[]
    for pi in permutations(range(p)):
        perms.append([sum(1<<pi[j] for j in range(p) if m>>j&1) for m in range(1<<p)])
    def canon(s):
        return min(tuple(sorted((pi[f],pi[u]) for f,u in s)) for pi in perms)
    @cache
    def val(s):
        assert ct['states']<490000
        ct['states']+=1
        if not s:return 0
        group={0}
        for _ in range(len(s)):
            for i,(f,u) in enumerate(s):
                if any(not (g&~(f|u) or f&~(g|v) or (f|g).bit_count()>d) for j in tuple(group) for g,v in [s[j]]):
                    group.add(i)
        if len(group)<len(s):
            return sum(val(canon([z for i,z in enumerate(s) if (i in group)==inside])) for inside in (True,False))
        if len(set(s))==1:
            f,u=s[0]
            if not u:return 1
            if len(s)==1:return 1+min(d-f.bit_count(),u.bit_count())
        best=999
        tried=set()
        for size in range(len(s),0,-1):
            for I in combinations(range(len(s)),size):
                if len({s[i][0] for i in I})>1:continue
                key=tuple(s[i] for i in I)
                if key in tried:continue
                tried.add(key)
                pool=0
                for f,u in key:pool|=u
                other=[z for i,z in enumerate(s) if i not in I]
                for order in permutations([j for j in range(p) if pool>>j&1]):
                    assert ct['actions']<2999000
                    ct['actions']+=1
                    choices=[]
                    for f,u in key:
                        arr=[]
                        for j in order:
                            x=1<<j
                            if u&x:
                                u^=x
                                arr.append((f|x,0 if f.bit_count()+1==d else u))
                        choices.append(arr or [None])
                    worst=1
                    for out in product(*choices):
                        assert ct['actions']<2999000
                        ct['actions']+=1
                        child=canon(other+[z for z in out if z])
                        worst=max(worst,1+val(child))
                        if worst>=best:break
                    best=min(best,worst)
                    if len(set(s))==1:break
        return best
    for n in range(1,N+1):
        ans=val(((0,(1<<p)-1),)*n)
        pred=fixed(n,p,d)
        print(n,p,d,ans,pred,ct,flush=True)
        assert ans==pred
solve(3,2,4)
solve(4,3,4)
