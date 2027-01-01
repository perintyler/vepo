from itertools import combinations,product
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
def check(q,first,second):
    pairs=[(i,q//2+(i+j)%(q//2)) for i in range(q//2) for j in range(q//3)]
    sites=[(u,j) for j,p in enumerate(pairs) for u in p]
    seen=set()
    for k in range(4):
        for W in combinations(sites,k):
            charge(4+3*k)
            r=s=t=v=0
            for i,j in W:
                s|=r&(1<<i)
                r|=1<<i
                t^=1<<j
                v|=1<<j
            key=(r,s if first else 0,t if second else v)
            if key in seen:return False
            seen.add(key)
    print(q,len(sites),len(seen))
    return True
for q in (6,8,10,12):
    assert check(q,True,True)
    assert not check(q,False,True)
    assert not check(q,False,False)
# Shared outside record between centers, one additional external at each.
# All four edges are outside the second read set of the empty path.
# Empty=0 and single edge=1 locally. Enumerate the local pair outputs.
for x,y,z in product(range(2),repeat=3):
    charge(20)
    if x==0 or y==0:continue # collision with empty
    # x,y are the two centers' pair bits, z is the shared outside pair bit.
    a=(x,1,1,1,1)
    b=(1,y,1,1,1)
    assert a==b
print('with replay',2*units)
