from block460 import *
from itertools import product
L=Work()
r=Random(460)
total=fails=0
for n in range(2,8):
    words=list(map(bytes,product(b'ab',repeat=n)))
    for _ in range(12):
        common={words[0],words[-1]}
        a,b=[common|set(r.sample(words,4)) for _ in (0,1)]
        c={s:r.randrange(1,9) for s in words if r.randrange(2)}
        t=Dictionary(n,a,b,c,L)
        R=Horizon(t,L).curves()
        h=count(t,R,L,3)
        brute=Counter(gap(t,R,x|t.fixed,L) for x in subsets(t.optional))
        assert h==brute
        total+=sum(h.values())
        fails+=sum(h.values())-h[0]
print(total,fails,dict(L))
G=0x88
mask=strict(0x30,0x37,G,4)
assert mask==7 and choose(0x57,0x71,mask)==0x51
print("adjacent tie",mask)
