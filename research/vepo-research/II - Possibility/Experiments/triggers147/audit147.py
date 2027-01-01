from branch import *
from itertools import permutations
from random import Random
rng=Random(14701)
tested=0
for n in range(1,8):
    for i in range(10):
        x=(1<<n)-1
        H=[(rng.randrange(x+1),rng.randrange(1,25)) for _ in range(2)]
        opt={}
        for perm in permutations(bits(x)):
            seq=list(accumulate(perm,or_,initial=0))
            c=sum(w for m,w in H for s in seq if m&s)
            for s in seq:opt[s]=min(c,opt.get(s,c))
        assert all(v==conditional(H,x,s) for s,v in opt.items())
        tested+=len(opt)
print('conditional',tested)
for tag,g,f,r,h,T in hard():
    w=Work()
    H,_=separate(h,T,w)
    leaves=0
    for x,j,y in boundaries(g,h,T,w):
        visit=set()
        stack=[0]
        while stack:
            s=stack.pop()
            if s in visit:continue
            w.charge('dp',1,250000)
            visit.add(s)
            free=x^s
            if not any(m&free and not m&s for m,v in H):
                leaves+=1
                continue
            stack.extend(s|k for k in bits(free) if not g.pred[k]&~s)
    print(tag,w['dp'],leaves)
