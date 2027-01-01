from fractions import Fraction as F
from math import e
units=0
def run(m):
    global units
    rem=F(1)
    p={}
    for t in range(1,m):
        p[t]=min(rem,F(m,(m-1)*(m-t)))
        rem-=p[t]
        if not rem:break
    assert not rem
    k=max(p)
    h=sum((F(1,m+1-q) for q in range(2,k+1)),F(0))
    u=h/(m*(1-h))
    d={1:1-u,**{q:(F(1,m)+u)/(m+1-q) for q in range(2,k+1)}}
    assert sum(d.values())==1 and min(d.values())>=0
    def bill(q,t):
        global units
        units+=1
        assert units<450000
        return 1+(m-1)*((q>t)+F(min(q,t),m-t+1))
    top=max(sum(z*bill(q,t) for t,z in p.items())/q for q in range(1,m+1))
    bot=min(sum(z*bill(q,t) for q,z in d.items()) for t in range(m+1))/sum(q*z for q,z in d.items())
    assert top==bot and float(top)<e
    if m in (2,3,4,5,10,20,40,80):print(m,k,float(top))
for m in range(2,81):run(m)
print('payoffs',units)
