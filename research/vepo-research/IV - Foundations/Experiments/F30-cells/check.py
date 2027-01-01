"""Small oracle and payload audit. All widths in bits."""
from collections import Counter
from itertools import combinations
from math import comb
from random import Random
from cells import Cells
from oracle import oracle

if not __debug__: raise RuntimeError
charges = Counter(reserved=20000)
def tick(kind, n=1):
    if charges.total()+n>180000: raise RuntimeError("aggregate ceiling")
    charges[kind] += n

def case(h,k,t,small=True):
    tick("params")
    c,d = Cells(h,k,t), Cells(h,k,t)
    if small:
        assert c.cells == oracle(h,k,t,lambda n:tick("partition",n))
    a,b = comb(h,k),comb(t,k)
    volume = ((a-1)//b).bit_length()
    exact = (a-1).bit_length()
    assert volume <= c.width <= min(exact,volume+(comb(2*k-1,k)-1).bit_length())
    if k>1: assert c.count*b <= a*comb(2*k-1,k)
    if small:
        outputs = set()
        for rank in range(2**c.width):
            tick("payload")
            word = bin(rank)[2:].zfill(c.width) if c.width else ""
            try:
                result=d.decode(word)
            except ValueError:
                assert rank>=comb(c.cells,k)
            else:
                assert rank<comb(c.cells,k)
                assert len(result)<=t and result<=set(range(h))
                outputs.add(tuple(sorted(result)))
        assert len(outputs)==comb(c.cells,k)
        choices=(s for i in range(k+1) for s in combinations(range(h),i))
    else:
        choices=[[], list(range(k)), list(range(h-k,h)), [i*h//k for i in range(k)]]
        choices.extend(rng.sample(range(h),rng.randrange(k+1)) for _ in range(50))
    for s in choices:
        tick("input")
        word=c.encode(s)
        result=d.decode(word)
        assert len(word)==c.width and len(result)<=t and set(s)<=result
    return c.cells,volume,c.width,exact

rng=Random(30)
wins=0
for h in range(1,10):
    for k in range(1,h+1):
        for t in range(k,h+1):
            m,lower,width,exact=case(h,k,t)
            wins+=width<exact
print("small strict wins",wins,"of",charges["params"])
print("h k t cells volume width exact")
for h,k,t in [(8,2,4),(9,4,6),(9,4,8),(10,4,5),(8,4,4),(12,3,6),(6,2,3),
              (256,16,64),(1024,32,256),(4096,12,512),(4096,32,32),
              (10000,100,199),(10000,100,200)]:
    print(h,k,t,*case(h,k,t,False))
print(charges,charges.total())

