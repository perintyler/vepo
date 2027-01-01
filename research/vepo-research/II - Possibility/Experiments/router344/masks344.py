from convex336 import *
from discover343 import search
from face338 import project
def library(V,L,tests):
    groups=defaultdict(set)
    for i in V:
        for f in L[i]:groups[f].add(i)
    full=set(frozenset(r)for r in groups.values()if files(r,L)<=8)
    extra=set(frozenset(r)for r in tests)|{frozenset([v])for v in V}
    key=lambda r:(-len(r),sorted(r))
    return sorted(full,key=key)+sorted(extra-full,key=key)
def block(A,B,masks):
    m=-1
    for x in A:m&=masks[x]
    for x in B:m&=~masks[x]
    return m
def mask_table(V,T):
    masks={x:0 for x in V}
    for i,t in enumerate(T):
        for x in t:masks[x]|=1<<i
    return masks
