from itertools import product
row=[v for v in range(16) if v.bit_count()>=2]
fits=[tuple(i for i in range(4) if v>>i&1) for v in range(16)]
rows=list(product(row,repeat=3))
choices=list(product(range(4),repeat=3))
bits={t:set() for t in choices}
inc={r:list(product(*(fits[v] for v in r))) for r in rows}
size=sum(map(len,inc.values()))
assert size==28**3
assert 4*size+64**2<200000
for r,cs in inc.items():
    for c in cs:bits[c].add(r)
remaining=set(rows)
selected=[]
while remaining:
    c=max(choices,key=lambda c:len(bits[c]))
    hit=bits[c].copy()
    assert len(hit)*8>=len(remaining)
    selected.append(c)
    remaining-=hit
    for r in hit:
        for j in inc[r]:bits[j].remove(r)
assert all(any(c in selected for c in opts) for opts in inc.values())
print('rows',len(rows),'cover',len(selected),selected)
print('charge',4*size+64**2)
