from fractions import Fraction as Q
from itertools import combinations,product
units=0
def charge(n):
    global units
    assert units+n<=600000
    units+=n
for m in (2,4,6,8,16,32,64,128):
    # two groups, sources inside each group and one source per crossing pair
    charge(30*m*m)
    t=Q(2,m+2)
    c=(1-t)/m
    d=Q(1,m*(m+2))
    # P has t J within each group plus c J per crossing pair
    # Q has (t-c) [[1,-1],[-1,1]] per crossing pair
    assert t>c>0 and t+m*c==1 and m*(t-c)==1-t
    # H diagonal d/2, off-diagonal d/(2(m-1)) within groups and d/2 across
    assert d/2 + (m-1)*d/(2*(m-1))==d
    assert 0<=d/2-d/(2*(m-1))<=d
    assert 2*m*d+m*m*d==1 and 2*m*d==t
    print(m,t,2*m)
# Blow up each vertex of the complete pair system on four trials.
# Both systems have matching number one and fractional matching number two.
for s in product((-1,1),repeat=4):
    charge(32)
    # uniform random pairing, independent pair signs
    a=sum(Q(1,12) for j,k,l in ((1,2,3),(2,1,3),(3,1,2)) if s[0]==s[j] and s[k]==s[l])
    # with prob half all aligned else opposite on random pairs
    b=Q(int(len(set(s))==1),4)+sum(Q(1,24) for j,k,l in ((1,2,3),(2,1,3),(3,1,2)) if s[0]!=s[j] and s[k]!=s[l])
    assert a==b
print('units',units)
