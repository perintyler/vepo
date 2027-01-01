from alg import *
from functools import lru_cache
import random,sys
print(sys.version)
work=0
def check(n,bits):
    global work
    R=list(runs(bytes(n),bits))
    @lru_cache(None)
    def best(i,k):
        global work
        if i==n:return d(k)+1
        low=best(i+1,k) if not bits[i] else 10**9
        for j in range(i+1,n+1):
            work+=1
            assert work<=3000000
            low=min(low,d(i)+d(j)+2+j-i+best(j,k+1))
        return low
    assert len(payload(group(R),bits))==best(0,0)
for n in range(1,12):
    for k in range(2**n):check(n,bytes((k>>j)&1 for j in range(n)))
rand=random.Random(230)
for n in [23,32,48]:
    for _ in range(12):check(n,bytes(rand.getrandbits(1) for _ in range(n)))
print('work',work)
for n in [10,100]:
    # enumerate all possible counts by independent gap savings
    R=[(120+i*9,121+i*9) for i in range(n)]
    assert len(group(R))==1
    print('ties',n,len(payload(R,bytes(1100))),len(payload(group(R),bytes(1100))))

