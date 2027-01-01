from itertools import islice,combinations
from random import Random
rng=Random(196)
catalog=list(islice(combinations(range(20),8),65536))
rank={c:i for i,c in enumerate(catalog)}
assert len(rank)==65536
counts=[1]
for j in range(10,0,-1):
    counts.append(counts[-1]*(2 if j<=6 else j//2))
counts.reverse()
n=sum(counts)
assert n==30586 and 65536+6*2*n<500000
work=len(rank)
for mode in range(6):
    used=set()
    offset=0
    history=[]
    chunks=[]
    for j,m in enumerate(counts):
        if not j:indices=list(range(m));end=m
        else:
            width=16 if j<=6 else j//2
            spacing=20 if j<=6 else 1<<width
            start=offset
            indices=[]
            for i in range(0,len(prev),width):
                w=sum(b<<k for k,b in enumerate(prev[i:i+width]))
                for p in (catalog[w] if j<=6 else (w,)):indices.append(offset+p)
                offset+=spacing
            chunks.append((start,offset,width,spacing,j))
            end=offset
        offset=end
        assert len(indices)==m
        used.update(indices)
        prev=[mode if mode<2 else rng.randrange(2) for i in indices]
        history.extend(prev)
    assert len(used)==n and offset<=2*n
    final_bit=prev[0]
    decoded=[]
    for start,end,width,spacing,j in chunks:
        for i in range(start,end,spacing):
            h=tuple(z for z in range(spacing) if i+z in used)
            v=rank[h] if j<=6 else h[0]
            decoded.extend(v>>k&1 for k in range(width))
    decoded.append(final_bit)
    assert decoded==history
    work+=offset
    print('case',mode,len(used),offset,len(decoded),final_bit)
print('units',work)
