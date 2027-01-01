from itertools import product
from math import prod
m=[]
for k in range(1,4):
    m.append(1 if k==1 else 1+2*sum(m)+k-1)
    offsets=[sum(m[:i]) for i in range(k)]
    assert sum(m)<=18
    # Prefix padding fixed to zero. Each h is forced by y. z=h AND x.
    histogram={}
    for bits in range(1<<sum(m)):
        x=tuple(((bits>>i)&((1<<n)-1)).bit_count() for i,n in zip(offsets,m))
        histogram[x]=histogram.get(x,0)+1
    rows=set()
    for x in histogram:
        row=[sum((1+d)*h for h,d in zip(y,x)) for y in product((0,1),repeat=k)]
        rows.add(tuple(t-row[0] for t in row))
    assert len(rows)==len(histogram)==prod(n+1 for n in m)
    print(k,m,sum(histogram.values()),len(rows))
