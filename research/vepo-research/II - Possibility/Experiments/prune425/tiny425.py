from trim425 import *
r=Random(425)
for n in range(1,6):
    for _ in range(50):
        d={x:(r.getrandbits(9-x.bit_count()),0) for x in range(1<<n)}
        for anchor in [None,r.randrange(1<<n)]:
            alive=set()
            for k in reversed(range(9)):
                for x,(bits0,c) in d.items():
                    j=k-x.bit_count()
                    if j<0 or not bits0>>j&1:continue
                    if k==8 and anchor in (None,x) or (x,j+1) in alive or any((x|a,j) in alive for a in onebits(((1<<n)-1)^x)):
                        alive.add((x,j))
            actual={(x,j) for x,(s,c) in prune(d,8,anchor).items() for j in range(9) if s>>j&1}
            assert actual==alive
print("passed 500")
