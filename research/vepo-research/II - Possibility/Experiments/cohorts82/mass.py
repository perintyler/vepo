from itertools import product
from pathlib import Path
import math,json
from collections import Counter
from decimal import Decimal,getcontext
getcontext().prec=45
for ff in ['10','100000','100001']:
    c,h=json.loads(Path(ff+'.json').read_text())
    h={int(x):n for x,n in h.items()}
    total=math.prod(sum(map(len,row)) for row in c)
    assert total==2028876595200
    if ff!='100001':
        explicit=Counter(math.prod(map(len,group)) for group in product(*c))
        assert explicit==h
    else:assert all(len({len(a) for a in part})==1 for part in c)
    mass=0
    count=0
    goal=(9*total+9)//10
    for x,n in sorted(h.items(),reverse=True):
        if mass+n*x>=goal:
            extra=(goal-mass+x-1)//x
            mass+=extra*x
            count+=extra
            break
        count+=n
        mass+=x*n
    assert mass>=goal>mass-x
    def enough(n):
        return sum(Decimal(x)*m*(1-Decimal(x)/total)**n for x,m in h.items())<=Decimal(total)/10
    lo,hi=0,total*10
    while lo+1<hi:
        mid=(lo+hi)//2
        if enough(mid):hi=mid
        else:lo=mid
    print(ff,'opt',count,mass-x,mass,'iid',hi)
