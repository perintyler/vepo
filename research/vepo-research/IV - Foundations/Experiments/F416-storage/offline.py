from itertools import combinations
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
def blocks(m):
    v=[(3*x,3*x+1,3*x+2) for x in range(m)]
    for x,y in combinations(range(m),2):
        z=((x+y)*((m+1)//2))%m
        for i in range(3):v.append((3*x+i,3*y+i,3*z+(i+1)%3))
    return v
def check(q,B):
    charge(10*len(B)+q)
    records=[0]*q
    sites=[]
    for j,block in enumerate(B):
        for i in block:
            sites.append((1<<i,1<<j))
            records[i]|=1<<j
    count=len(sites)
    charge(4*(1+count+count*(count-1)//2))
    transcript=set()
    plans={}
    for a in range(-1,count):
        for b in range(-1,a if a>=0 else 0):
            x,y=sites[a] if a>=0 else (0,0)
            if b>=0:
                x|=sites[b][0]
                y|=sites[b][1]
            if x not in plans:
                charge(q)
                plans[x]=0
                for i,z in enumerate(records):
                    if x>>i&1:plans[x]|=z
            if plans[x].bit_count()>q:return False
            key=x,y&plans[x]
            if key in transcript:return False
            transcript.add(key)
    assert len(transcript)==1+count+count*(count-1)//2
    print(q,len(B),count,len(transcript),max(v.bit_count() for v in plans.values()))
    return True
for m in range(1,11,2):
    q=3*m
    B=blocks(m)
    pairs=[tuple(sorted(p)) for block in B for p in combinations(block,2)]
    assert sorted(pairs)==list(combinations(range(q),2))
    assert check(q,B)
assert not check(9,[(0,1,2),(1,2,3)])
print('with replay',2*units)
