from pathlib import Path
import json,sys
from itertools import product, combinations
from collections import Counter
from random import Random
from whole import bits,design
root=Path(sys.argv[1])
def rank(entries):
    # independent reduction from low pivots
    data=list(entries)
    size=0
    while data:
        if 0 in data:return -1
        pivot=min(a&-a for a in data)
        i=next(i for i,v in enumerate(data) if v&pivot)
        x=data.pop(i)
        data=[v^x if v&pivot else v for v in data]
        size+=1
    return size
for path in sorted(root.glob('[0-9][0-9][0-9][BU].json')):
    ans,rows,var=json.loads(path.read_bytes())
    upper=[r[-1] for r in rows]
    lower=Counter(r[-2] for r in rows)
    for k,(l,d,cols) in ans.items():
        assert all(0<=c<2**d for c in cols.values())
        checked={s:rank(cols.get(str(v),0) for v in bits(s))==s.bit_count() for s in set(upper)}
        missed=sum(not checked[s] for s in upper)
        assert missed<=int(k)
        assert any(t.bit_count()>=l and sum(n for u,n in lower.items() if u&t==t)>int(k) for t in lower)
        print(path.name,k,l,d,missed)
# Tightness of single-source lower and a failure of rank = max width
for w in range(1,9):
    def trace(x,i):
        z=(x>>i)
        return (z&-z).bit_length()
    for i in range(w):
        assert {trace(x,i) for x in range(1<<w)}=={trace(x,i) for x in [0,*bits((1<<w)-1)]}
    assert len({trace(x,0) for x in range(1<<w)})==w+1
edges=[x+y for x,y in combinations([1,2,4,8],2)]
(d,t,m),cols=design(edges,Counter(),Random(87))
assert (d,m)==(3,2)
assert all(len({sum(bool((cols[v]&r).bit_count()%2)*v for v in bits(e)) for r in range(8)})==4 for e in edges)
# Four binary columns pairwise covering need at least five rows. Each
# must be balanced in four rows, leaving three columns up to complement.
words=[0,7,11,13,14]
assert all(len({r&e for r in words})==4 for e in edges)
print('controls passed')
