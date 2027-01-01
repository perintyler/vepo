from policy207 import *
from random import Random
rng=Random(207)
for i in range(80):
    p={}
    for j in range(rng.randint(1,7)):
        z=rng.getrandbits(j)&rng.getrandbits(j)
        p[1<<j]=z|union(p[b] for b in bits(z))
    if i<6:
        p={1:0,**{1<<b:1 for b in range(1,7)}}
        if i%2:p=inverse(p)
    n,r,k,u,*_=cube(p)
    gain,flip,size,t,j,A=action(p,r,n)
    if flip:p=inverse(p)
    s=inverse(p)
    U=sum(p)
    mins=sum(b for b in p if not p[b])
    tops=sum(b for b in p if not s[b])
    ideals=[x for x in range(U+1) if not any(p[b]&~x for b in bits(x))]
    assert n==len(ideals)
    def frontier(y):
        return sum(b for b in p if (not s[b]&y if y&b else not p[b]&~y))
    T=[(y,frontier(y))for y in ideals]
    selected=0
    for x in ideals:
        if max((x&mins).bit_count(),(tops&~x).bit_count())>r:continue
        selected+=1
        charge=0
        for y,F in T:
            W.charge("targets",1,4000000)
            use=bool(j and (y&A).bit_count()<=t)
            z=x&~(s[j]|j) if use else x
            cost=((z^y)&F).bit_count()
            for b in bits((z^y)&F):
                z=z|p[b]|b if y&b else z&~(b|s[b])
            assert z==y
            charge+=use+cost
        assert u-charge>=gain
        W.charge("witness",int(bool(j)))
    assert selected==k
print(W)
