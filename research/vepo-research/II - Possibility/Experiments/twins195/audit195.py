from factor195 import *
from types import SimpleNamespace
from ideal_index import Ideals
from multi193 import solve as word,replay
from random import Random
t,p,rr=next(inputs())
s=inverse(p)
up,lo,o=orders(p,s)
d=DD(o)
a=d.direct(up,lo)
w,r,hist=d.histogram(a)
h=1<<75
hist2,f,metrics=factor(p,h)
print('direct',w,r,len(d.edges),d.entries,sum(hist.values()),max(hist),sum(i*v for i,v in hist.items())/sum(hist.values()))
assert sum(hist.values())==sum(hist2.values())
g=SimpleNamespace(pred=p,succ=s,universe=sum(p))
idx=Ideals(g,W)
rng=Random(195)
def sample(flag):
    yes,no=(p[h]|h,0) if flag==1 else (0,s[h]|h) if flag==0 else (0,0)
    m=g.universe&~(yes|no)
    return yes|idx.select(m,rng.randrange(idx.size(m)))
for i,j in [(-1,-1),(0,0),(0,1),(1,0),(1,1)]:
    saved=Counter()
    for _ in range(400 if i<0 else 100):
        x,y=sample(i),sample(j)
        z=word(g,x,y,sum(p),W)
        assert W['residual']<=200000 and len(z)==f(x,y) and replay(g,x,z)==y
        saved[d.evaluate(a,x,y)-len(z)]+=1
    print(i,j,saved)
print(W)
