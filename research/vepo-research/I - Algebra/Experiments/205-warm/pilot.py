from input import *
from cutrank import family
from progress import _bits
from ports import Ports
p=Ports(d)
n=len(d)
for blocks in [2,3,4,5,6,8]:
    a=sum(1<<i for i in range(n) if (i*blocks//n)%2==0)
    print(blocks,[len(family((d[j]&(p.borders(s)[0]|(p.full^s)) for j in _bits(s)))[0]) for s in (a,p.full^a)])
