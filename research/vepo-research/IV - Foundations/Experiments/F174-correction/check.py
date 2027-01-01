from math import comb,log2
from fractions import Fraction as F
from itertools import product
units=0
def tick(n=1):
    global units
    units+=n
    assert units<550000
def volume(t,b,l):
    tick(1+min(l,b))
    return sum(comb(l,j)*F(2)**min(t-l,b-2*j) for j in range(min(l,b)+1))
for t in range(1,31):
    for b in range(t+1):
        v=max(volume(t,b,l) for l in range(t+1))
        assert volume(t,b,t)<=v<=min(2**t,(t+1)**2*volume(t,b,t))
        if b==1:assert v==F(t+3,2)
for t in (5,13,29,61,125):
    print(t,'one-extra bits',t+2-(t+3).bit_length())
def syndrome(x,n):
    v=0
    for i in range(n):
        if x>>i&1:v^=1+i//4
    return v
def test(t):
    n=t-1
    centers=[c for c in range(1<<n) if syndrome(c,n)==0]
    assert len(centers)*(t+3)==1<<(t+1)
    hist=[0]*len(centers)
    for x,b in product(range(1<<n),range(1<<t)):
        z=syndrome(x,n)
        tag=(b>>n)*2+((b&((1<<n)-1)).bit_count()&1)
        true=x if not z else x^(1<<(4*(z-1)+tag))
        accepts=[]
        for i,c in enumerate(centers):
            tick()
            diff=x^c
            if diff==0:
                accepts.append(c)
                hist[i]+=1
            elif diff.bit_count()==1:
                j=diff.bit_length()-1
                recovered=(j&1)^((b&((1<<n)-1)&~(1<<j)).bit_count()&1)
                if (j%4)//2==b>>n and recovered==b>>j&1:
                    accepts.append(c)
                    hist[i]+=1
        assert accepts==[true]
    print(t,'centers',len(centers),'covered counts',hist)
for t in (1,5):test(t)
for b in (0,20,40,60,80,100,120,160,200):
    v=max(volume(200,b,l) for l in range(201))
    print('budget',b,'lower bits/chain',round(1-log2(v)/200,5))
print('units',units)
