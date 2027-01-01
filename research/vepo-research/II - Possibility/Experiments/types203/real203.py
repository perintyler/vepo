from typed203 import *
from engine194 import inputs
from edit_routes import shortest
from random import Random
w=Work()
plain=Work()
for t,p,rr in inputs():
    g=groups(p)
    rows=classes(g,w)
    base=w.copy()
    for x,y,*goals in rr:
        for m,d,s,k,count,path in goals:
            word=solve(g,rows,x,y,m,w)
            assert len(word)==k
    print(t,len(p),len(rows),dict(w-base))
print('real',w)
rng=Random(203)
for n in (225,2048):
    h=1<<(n+1)
    u=(h<<3)-1
    mid=h-2
    top=h*6
    p={1:0,h:h-1,2*h:2*h-1,4*h:2*h-1}
    p.update({b:1 for b in bits(mid)})
    g=groups(p)
    r=classes(g,w)
    targets=[0,1,(h-1),h*2-1,u,u&~(4*h),u&~(2*h)]+[rng.getrandbits(n)<<1|1 for i in range(4)]
    assert len(r)==4
    start=w.copy()
    for x in targets:
        for y in targets:
            for m in (u,rng.getrandbits(n+4)):
                word=solve(g,r,x,y,m,w)
                if n==225:assert len(word)==len(shortest(g,x,y,m,plain))
    print(n,len(p),len(r),w-start,plain if n==225 else '')
print(w)
