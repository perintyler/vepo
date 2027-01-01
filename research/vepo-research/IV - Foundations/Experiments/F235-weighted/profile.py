from fractions import Fraction as Q
from math import log2
ops=0
def step():
    global ops
    assert ops<190000
    ops+=1
def path(parts):
    cost=0
    h=1
    assert sum(d for d,v,f in parts)==1
    for d,v,f in parts:
        cost+=2*d*(h+d*v/2)*f
        h+=d*v
    return cost,h
assert 3**75<2**119
a=Q(13,63)
b=Q(1,2)
low=max((path([(Q(i,1000),b,Q(81,100)),(1-Q(i,1000),a,1)])[0],i) for i in range(1001))
ops+=1001
print('lower',low,float(low[0]))
H=Q(40,29)
u=Q(4,5)*H
parts=[((u-1)*Q(5,3),Q(3,5),Q(4,5)),((H-u)*3,Q(1,3),1)]
U,h=path(parts)
assert h==H
print('upper',U,float(U),parts)
for i in range(1001):
    y=Q(1)+Q(i,1000)
    def line(v,f):return (y-f)/v
    if y<=Q(5,4):assert line(Q(1,3),1)<=min(line(Q(3,5),Q(4,5)),line(1,Q(1,4)))
    elif y<=Q(13,8):assert line(Q(3,5),Q(4,5))<=min(line(Q(1,3),1),line(1,Q(1,4)))
    else:assert line(1,Q(1,4))<=min(line(Q(1,3),1),line(Q(3,5),Q(4,5)))
    for j in range(101):
        step()
        v=Q(j,100)
        f=min(1,Q(5,4)-Q(3,4)*v,Q(13,8)-Q(11,8)*v)
        assert y-f>=v*min(line(Q(1,3),1),line(Q(3,5),Q(4,5)),line(1,Q(1,4)))
print('checks',ops)
