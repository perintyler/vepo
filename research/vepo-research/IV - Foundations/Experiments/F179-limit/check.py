from itertools import product
units=0
def inspect(x):
    global units
    n=len(x)
    pivots=set()
    hits=0
    for i in range(n):
        units+=1
        assert units<420000
        row=((i+j)%n for j in (0,1,3))
        pos=list(row)
        errors=[j for v,j in enumerate(pos) if x[j]!=v]
        if not errors:
            hits+=1
            pivots.update(pos)
        if len(errors)==1:pivots.update(errors)
    assert 4*hits<=n and 8*len(pivots)<=7*n
    return len(pivots)
for n in range(6,10):
    print('cyclic',n,'max pivotal',max(inspect(x) for x in product(range(3),repeat=n)))
print('units',units)
