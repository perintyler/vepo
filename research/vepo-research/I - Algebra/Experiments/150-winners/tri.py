from parity import parts,vector
from evidence import partition,join
from functools import cache
from collections import defaultdict
k=4
d=k-1
groups=defaultdict(list)
p=[partition(k,((i,m.index(x)) for i,x in enumerate(m))) for m in parts(k,k)]
for a in p:
    for b in p:
        if join(a,b)==a:groups[k-len(set(a)),k-len(set(b))].append((a,b))
def compatible(f,g):return (vector(f)&vector(g,True)).bit_count()%2
pairs=[]
for x,y in sorted(groups,key=lambda key:sum(key)):
    rows=groups[x,y]
    cols=groups[d-y,d-x]
    masks=[sum(compatible(f,g)<<i for i,g in enumerate(cols)) for f in rows]
    @cache
    def best(u):
        return max(([(i,((m&~u)&-(m&~u)).bit_length()-1)]+best(u|m) for i,m in enumerate(masks) if m&~u),key=len,default=[])
    solution=best(0)
    print(x,y,len(rows),len(cols),len(solution),best.cache_info().currsize,solution)
    pairs.extend((rows[i],cols[j]) for i,j in solution)
print('total',len(pairs))
for i,(f,g) in enumerate(pairs):
    assert compatible(f,g) and all(not compatible(a,g) for a,b in pairs[:i])
