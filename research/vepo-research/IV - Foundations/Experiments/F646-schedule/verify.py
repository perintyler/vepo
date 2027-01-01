from itertools import product
waves=[(25,46,37),(6,17,24,35),(2,36,14,57),(26,13,47,5)]
units=256*16+500
assert units<=5000 and 2*(785920+units)<=1600000
edges=set()
for w in waves:
    pairs=[divmod(i,10) for i in w]
    assert all(a<b<8 for a,b in pairs) and len(set().union(*pairs))==2*len(w)
    edges.update(pairs)
assert len(edges)==15
tested=0
for bits in product(range(2),repeat=8):
    if not 0<sum(a!=b for a,b in zip(bits,bits[1:]+bits[:1]))<=4:continue
    counts=[0]*8
    for a,b in edges:
        if bits[a]!=bits[b]:counts[a]+=1;counts[b]+=1
    assert max(counts)>=3
    tested+=1
print("schedule",waves,"tested",tested,"units",units)
