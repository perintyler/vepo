from itertools import product
from products import bits
import json
ds,boxes,_=json.load(open('B.json'))
work=0
for b in boxes:
    if len(b)<3:continue
    i,j,k=[p for p,s in b]
    local=[r for r in boxes if all(p in (i,j,k) for p,s in r)]
    viable=set()
    for a,x,y in product(bits(ds[i]),bits(b[1][1]),bits(b[2][1])):
        work+=1
        d={i:a,j:x,k:y}
        if all(any(not d[p]&s for p,s in r) for r in local):viable.add((x,y))
    print(b,len(local),sorted(viable))
assert work<10000
print(work)
