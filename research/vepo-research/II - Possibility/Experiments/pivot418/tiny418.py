from pin418 import *
r=Random(418)
L=Lim()
for j in range(30):
    keys=[b'aa',b'ab',b'ba',b'bb']
    a=set(r.sample(keys,r.randrange(5)))
    b=set(r.sample(keys,r.randrange(5)))
    t=Table(2,a,b,Counter({s:r.randint(1,5) for s in keys}),L)
    old=sum(t.index[x] for x in a)
    for q in masks(t.opt):
        for u,o in (restrict(t,old,q),restrict(t,old^q,t.opt^q)):
            for d in masks(u.opt):
                assert t.choose(o^d)==u.choose(o^d)
print("passed",dict(L))
