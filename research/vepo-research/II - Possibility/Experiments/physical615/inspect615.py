from phys615 import *
from collections import Counter
V,C,H,L,N,K,n=instance()
G={i:set() for i in V}
for r in C+[k[2:4] for k in K]:
    s=set(map(abs,r))-{TRUE}
    for t in s:G[t].update(s-{t})
O,J=min_fill(G,Work())
print('last',O[-75:])
for row in sorted(C,key=lambda x:-len(x))[:16]:
    print(len(row),sum(abs(t) in O[-75:] for t in row),row)
cnt=Counter(t for r in C for t in r)
print('top',[(j,cnt[j],cnt[-j],len(G[j])) for j in O[-18:]])
print('classes',Counter((sum(t>0 for t in r),sum(t<0 for t in r)) for r in C if len(r)>5))
