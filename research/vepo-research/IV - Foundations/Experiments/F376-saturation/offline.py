from fractions import Fraction as F
from math import ceil
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k

def check(W,R):
    H=sum(W)
    assert H<=R*W[-1]
    cuts={F(0),F(1)}
    start=0
    charge(R+len(W))
    for w in W:
        end=start+w*R
        for t in range(start//H+1,ceil(F(end,H))):
            cuts.add(F(t*H-start,w*R))
        start=end
    grid=sorted(cuts)
    charge(R+(len(grid)-1)*len(W))
    loads=[0]*R
    for lo,hi in zip(grid,grid[1:]):
        u=(lo+hi)/2
        s=0
        prev=-1
        for w in W:
            t=int((s+u*w)*R/H)
            assert prev<t<R
            loads[t]+=w*(hi-lo)
            s+=w
            prev=t
    assert loads==[F(H,R)]*R
    return len(grid)-1
cases=0
for m in range(2,11):
    for name,p in [('flat',[1]*m),('linear',list(range(m,0,-1))),
                   ('geometric',[2**j for j in reversed(range(m))])]:
        W=[sum(p[i:]) for i in range(m-1)]
        threshold=ceil(F(sum(W),W[-1]))
        assert threshold==1 or (threshold-1)*W[-1]<sum(W)
        if name=='flat':assert threshold==ceil(F(m*(m+1)-2,4))
        for R in (threshold,threshold+1,2*threshold):
            size=check(W,R)
            cases+=1
            if m in (3,6,10) and R==threshold:
                print(m,name,R,size,F(sum(W),sum(p)))
print('cases',cases,'units with replay',2*units)
