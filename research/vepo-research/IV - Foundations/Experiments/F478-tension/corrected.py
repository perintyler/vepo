from random import Random
from collections import Counter
units=0
def charge(n=1):
    global units
    assert units+n<=750000
    units+=n

def check(n,rows):
    charge(n+len(rows))
    ends=[0]*(n+1)
    starts=[0]*(n+1)
    count=[0]*(n+1)
    diff=[0]*(n+1)
    excess=0
    for row in rows:
        i,j,k=sorted(row)
        assert 0<=i<j<k<n
        for a in row:count[a]+=1
        starts[i]+=1
        ends[k]+=1
        diff[i+1]+=1
        diff[j]-=1
        diff[j+1]-=1
        diff[k]+=1
        excess+=k-i-2
    h=r=g=m=0
    losses=cost=imb=missing=0
    gaps=0
    for t in range(n):
        assert 0<=count[t]<=3
        missing+=3-count[t]
        g+=diff[t]
        # g is signed missed incidences (one before minus two before).
        step=starts[t]-ends[t]
        r=(r+count[t])%3
        assert (step+r-g+count[t])%3==0
        h+=step
        m+=h
        losses+=h%3
        cost+=(5*h+2)//3
        imb+=int(r!=0)
    b=sum(c<3 for c in count[:n])
    assert m==2*len(rows)+excess
    assert losses>=imb-excess-b
    assert 3*cost>=10*len(rows)+4*excess+imb-b
    return losses,imb,excess,b,cost

rng=Random(478)
for n in (6,9,12,30,60):
    for _ in range(600):
        order=list(range(n))
        rows=[]
        for layer in range(3):
            rng.shuffle(order)
            rows.extend(tuple(order[t:t+3]) for t in range(0,n,3) if rng.randrange(8)>0)
        check(n,rows)
for n in (30,300,3000):
    for label,rows in [
        ('regular',[(t,t+1,t+2) for t in range(0,n,3) for _ in range(3)]),
        ('corridor',[(t,t+1,t+2) for t in range(0,n-3,3)]+[(t+1,t+2,t+3) for t in range(0,n-3,3) for _ in range(2)]),
        ('skips',[(t,t+2,t+3) for t in range(n-3)])]:
        print(n,label,check(n,rows))
print('charged incl replay',2*units)
