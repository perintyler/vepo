from itertools import product
units=sum((b+1)**3*5 for b in range(3,19))+sum(2**b*b for b in range(3,13))
assert units<=750000
for b in range(3,19):
    n=3*b-1
    tight=[]
    for x,y,z in product(range(b+1),repeat=3):
        if z>min(x,y):continue
        u=n-x-y+z
        val=max(n+x,n+y,x+y+2*u)
        assert val>=4*b-1
        if val==4*b-1:tight.append((x,y,z))
    assert sorted(tight)==[(b-1,b,0),(b,b-1,0),(b,b,0)]
    assert (2*b-1)%b!=0 and (b-1)*2>b
    if b>12:continue
    # First probe b high A, b-1 low B per chain. Core b per side.
    # Unused U_Y pages contiguous. Select subset requiring them,
    # each other chain can force two dedicated pages.
    rows=[set(range((h*(b-1))//b, ((h+1)*(b-1)-1)//b+1)) for h in range(b)]
    assert len(set.union(*rows))==b-1
    overhead=max(len(set().union(*(rows[h] for h in range(b) if mask>>h&1)))-mask.bit_count()
                 for mask in range(1<<b))
    assert overhead==(b-1)//2
    print(b,6*b-2,4*b-1,4*b-1+overhead)
print("units",units)
