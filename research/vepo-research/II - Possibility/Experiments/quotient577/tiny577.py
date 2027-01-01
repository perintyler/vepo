from build577 import *
from random import Random
r=Random(577)
w=Work()
for i in range(36):
    tab={s:(r.randrange(4),r.randrange(4)) for s in range(8)}
    extended={s|(t<<3):(v+4*t,m^(t<<2)) for s,(v,m) in tab.items() for t in range(4)}
    for mode in range(3):
        (a,_),(b,_)=solve(tab,mode,2,w)
        sizes=[]
        for order in permutations(range(5)):
            dd=compile_dd(extended,order,mode)
            sizes.append(len(dd[1])-1)
            assert all(check(dd,s)==(v,m if mode==2 else 0) for s,(v,m) in extended.items())
        assert (min(sizes),max(sizes))==(a,b)
print('exhaustive',36*3*120,dict(w))
assert max(s for s in [0,1])==1 and [0,0,1,2][2]!=[0,0,1,2][3]
