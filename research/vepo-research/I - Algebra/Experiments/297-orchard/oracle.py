from orchard import Witness,minimum,feasible
from canopy import combined
from pooled import project,join
from itertools import combinations
from random import Random
rng=Random(297)
bank=[(x,y,z,z) for x in range(1,7) for y in range(1,x+1) for z in range(1,y+1)]
tests=0
contexts=[]
for t in range(1,8):
    for n in range(7):
        w=Witness(n,t,0,0)
        f=combined(w.paths(),3)
        contexts.append((n*t,n,t,f))
        for _ in range(10):
            p=rng.choice(bank)
            ww=rng.randint(n*(t+1),n*(t+2)+6)
            ee=rng.randint(n,n*(t+1)+6)
            expect=any(x<=ww and y<=ee for x,y in project(join((p,),f)))
            assert feasible(p,Witness(n,t,ww,ee))==expect
            tests+=1
contexts.sort()
count=0
for _ in range(200):
    p=rng.choice(bank)
    rivals=rng.sample(bank,rng.randint(1,5))
    w=minimum(p,rivals)
    match=None
    for u,m,t,f in contexts:
        count+=1
        for x,y in project(join((p,),f)):
            if not any(a<=x and b<=y for a,b in project(join(rivals,f))):
                match=(u,m)
                break
        if match:break
    assert (None if w is None else (w.files,w.roots))==match,(p,rivals,w,match)
print('budget tests',tests,'minimum instances',200,'direct sums',count)
