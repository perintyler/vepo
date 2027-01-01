from input import *
from streams import Stream,overhead
from progress import _bits
from random import Random
order=[7,8,9,10,6,0,392,11,12,1,2,393,376,13,14,3,377,15,4,5]
order.extend(i for i in reversed(range(432)) if i not in order)
base=h.base.index
forced=tuple(sum(h.groups[i] for i in _bits(base.unrank(a))) for a in range(base.size))
rng=Random(189)
print(TIP,len(forced),len(order))
for marks in ([0,6,20,32,64,128,256,432],list(range(433))):
    batches=[sum(1<<i for i in order[a:b]) for a,b in zip(marks,marks[1:])]
    v=[0]*len(marks);v[0]=len(forced)
    acc=0
    for j,g in enumerate(batches,1):
        acc|=g
        v[j]=sum(1<<((acc&~f).bit_count()) for f in forced)
    widths=[(x-1).bit_length() for x in v]
    delta=overhead(forced,batches,widths)
    actual=[w+delta for w in widths]
    print(len(marks),delta,actual[:12],actual[-1],flush=True)
    z=Stream(forced,base.combine,batches,actual)
    print(sorted(Counter(z.lengths).items()),min(z.lengths),max(z.lengths),flush=True)
    assert all(z.read(z.encode(a,f,actual[0]),actual[0])[0]==a for a,f in enumerate(forced))
    checks=0
    for _ in range(3):
        a,b=rng.randrange(base.size),rng.randrange(base.size)
        x,y=rng.getrandbits(432)|forced[a],rng.getrandbits(432)|forced[b]
        c=base.combine(a,b)
        L=actual[-1]
        wx,wy,wz=z.encode(a,x,L),z.encode(b,y,L),z.encode(c,x|y,L)
        for k in range(actual[0],L+1):
            left,right=wx>>(L-k),wy>>(L-k)
            assert z.merge(left,right,k)==wz>>(L-k)
            checks+=1
        due=0
        for j,bits in enumerate(actual):
            if j:due|=batches[j-1]
            A,val,known=z.read(wx>>(L-bits),bits)
            assert A==a and not due&~known and val==x&known
    print(checks,flush=True)
