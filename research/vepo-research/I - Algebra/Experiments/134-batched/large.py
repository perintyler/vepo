from probes import discover
from curvature import pinned_split
from teams import factor
from math import comb
from itertools import combinations
from collections import Counter
m=36
g=[(i,i+1,[[0,2],[2,0]]) for i in range(0,2*m,2)]
for i in range(0,2*m-2,2):
    g.extend([(i,i+2,[[0,0],[0,1]]),(i+1,i+2,[[0,0],[0,-1]])])
def paired(scores):
    return [v for i in range(0,2*m,2) for v in [max((0,1),key=lambda t:scores[i][t]+scores[i+1][t])]*2]
z=factor([2]*(2*m),g,paired)
a=discover([2]*(2*m),paired,batched=True)
assert a.blocks==z.blocks
print("paired queries",a.rank,a.calls,a.basis_calls,a.insertion_calls,a.prefix_calls,a.pair_calls)
assert z.blocks==tuple((i,i+1) for i in range(0,2*m,2))
print('paired',m,2**m,z.rank,z.calls,z.bits,len(z.blocks))
n=40
count,pins,arcs,base=pinned_split(n,list(combinations(range(n),2)))
terms=[(i,j,[[w*(a<b) if a<=b else base+1 for b in range(3)] for a in range(3)]) for (i,j),w in Counter(arcs).items()]
def balanced(scores):
    def gain(v):
        return sum(scores[i][b]-scores[i][a] for i,a,b in [(1+v,0,1),(n+2+v,0,2),(2*n+2+v,1,2)])
    high=set(sorted(range(n),key=gain)[n//2:])
    x=[int(i in high) for i in range(n)]
    return (0,*x,1,*(2*v for v in x),*(1+v for v in x),2)
z=factor([3]*count,terms,balanced)
a=discover([3]*count,balanced,batched=True)
assert a.blocks==z.blocks
print("balanced queries",a.rank,a.calls,a.basis_calls,a.insertion_calls,a.prefix_calls,a.pair_calls)
assert sorted(map(len,z.blocks))==[1,1,1,3*n]
print('balanced',n,comb(n,n//2),z.rank,z.calls,z.bits,len(z.blocks))
