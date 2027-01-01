from slice417 import *
from itertools import permutations
for a in range(256):
    for z in range(256):
        r=a&z
        for j in range(7):r|=a&(r<<1)
        assert r==flood(z,a)
print("holes 65536")
L=Lim()
r=Random(417)
n=3
for _ in range(35):
    c={s:r.randrange(15) for s in range(1<<n)}
    out=[r.randrange(15) for j in range(4)]
    best=conv([min(v for s,v in c.items() if s.bit_count()==i) for i in range(4)],out,L)
    def evaluate(seq):
        i=j=0
        val=0
        for k,x in enumerate(seq,1):
            i|=x
            j+=int(x==0)
            val=max(val,c[i]+out[j]-best[k])
        return val
    h,seq,_=solve(c,7,best,out,31,L)
    assert h==evaluate(seq)==min(map(evaluate,permutations([1,2,4,0,0,0])))
print("passed",dict(L))
