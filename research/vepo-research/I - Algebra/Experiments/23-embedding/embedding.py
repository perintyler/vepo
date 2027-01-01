"""Index possible and forced links for deletion-only named uncertainty."""
from bisect import bisect_left
from collections import defaultdict
from itertools import pairwise


def coverage(source,target):
    # Entry i is maximum prefix size before old position i.
    done=0
    result=[]
    for x in source:
        result.append(done)
        if done<len(target) and target[done]==x:
            done+=1
    if done!=len(target):
        raise ValueError("inconsistent deletion evidence")
    return result


class Index:
    def __init__(self,source,target):
        self.source=source
        self.m=len(target)
        self.prefix=coverage(source,target)
        self.suffix=coverage(source[::-1],target[::-1])[::-1]
        self.pairs=defaultdict(list)
        for j,link in enumerate(pairwise(target)):
            self.pairs[link].append(j)
        self.forced={i:p for i,(p,q) in enumerate(zip(self.prefix,self.suffix))
                     if p+q<self.m}

    def status(self,a,b):
        if not 0<=a<b<len(self.source):
            return 'never'
        if a in self.forced and self.forced.get(b)==self.forced[a]+1:
            return 'always'
        hits=self.pairs.get((self.source[a],self.source[b]),())
        i=bisect_left(hits,self.m-2-self.suffix[b])
        return 'sometimes' if i<len(hits) and hits[i]<=self.prefix[a] else 'never'


def joint(source,target,links):
    # Every requested adjacency forces its two endpoints and forbids
    # the open interval. Prefix sums detect overlaps in linear time.
    n=len(source)
    endpoints=set()
    delta=[0]*(n+1)
    for a,b in links:
        if not 0<=a<b<n:
            return False
        endpoints.update((a,b))
        delta[a+1]+=1
        delta[b]-=1
    masks=defaultdict(int)
    for i,t in enumerate(target):
        masks[t]|=1<<i
    reachable=1
    blocked=0
    for i,s in enumerate(source):
        blocked+=delta[i]
        if blocked:
            if i in endpoints:
                return False
            continue
        take=(reachable&masks.get(s,0))<<1
        reachable=take if i in endpoints else reachable|take
        if not reachable:
            return False
    return bool(reachable>>len(target))
