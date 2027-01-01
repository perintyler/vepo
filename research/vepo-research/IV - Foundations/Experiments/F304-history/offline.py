from itertools import product, combinations
from math import comb, prod, exp, log
from collections import defaultdict
from fractions import Fraction as Q

used = 0
def reserve(n):
    global used
    assert used + n <= 1200000
    used += n

strict = panels = 0
for rule in range(256):
    f = [(rule >> x) & 1 for x in range(8)]
    if any(f[x] > f[x|y] for x in range(8) for y in range(8)):
        continue
    for mask in range(1,7):
        success = [int(f[x & mask] == f[x | (7^mask)]) for x in range(8)]
        groups = defaultdict(list)
        reserve(8**3)
        for table in product(range(8), repeat=3):
            hist = tuple(sum(x>>i & 1 for x in table) for i in range(3))
            groups[hist].append(sum(success[x] for x in table))
        for hist, values in groups.items():
            reserve(1)
            plug = sum(success[x]*prod(h if x>>i&1 else 3-h for i,h in enumerate(hist)) for x in range(8))
            assert 9*sum(values)==len(values)*plug
            strict += int(min(values)<max(values))
            panels += 1
print("column count panels", panels, "strict Jensen for square", strict)
# Actual and independence plug-in probabilities for OR.
mass = [153,1,1,361,281,1,1,1]
assert sum(mass)==800
def scores(m):
    return (Q(sum(v for x,v in enumerate(mass) if x&m),800),
            1-prod(Q(sum(v for x,v in enumerate(mass) if not x&t),800) for t in (1,2,4) if t&m))
values = {m:scores(m) for m in [3,5,6]}
print("actual and product",values)
assert values[3][1]>values[5][1] and values[3][0]<values[5][0]
for n in range(2,65):
    for b in range(1,n):
        s=min(b,n-b)
        m=n if s==b else 2*s
        vol=sum(comb(s,t)*comb(m-s,t) for t in range(s//16+1))
        reserve(1)
        assert log(comb(m,s)/vol) >= .59*s*log(m/s)
        for eps in (1/128,1/1024,1/65536):
            reserve(1+s)
            lo,hi=(1-exp(-a/s) for a in (1,1+128*eps))
            kl=s*(hi*log(hi/lo)+(1-hi)*log((1-hi)/(1-lo)))
            assert kl < 100000*eps**2
            assert 31/32*(1-exp(-1))-(1/32+exp(-2))>eps
            for missed in range(1,s+1):
                gap=31/32*((1-lo)**missed*(1-hi)**(s-missed)-(1-hi)**s)
                assert gap>16*eps*missed/s
print("hard templates n<=64 passed, units",used)

