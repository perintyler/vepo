from itertools import product,combinations
from functools import reduce
from operator import or_
W=list(product(range(3),repeat=3))
def avoids(x,y):return all(a!=b for a,b in zip(x,y))
H=[sum(1<<i for i,x in enumerate(W) if avoids(x,y)) for y in W]
def cover():
    tested=0
    for n in (4,5):
        for rest in combinations(range(1,27),n-1):
            tested+=1
            if reduce(or_,(H[i] for i in rest),H[0])==(1<<27)-1:
                return [W[i] for i in (0,)+rest],tested
C,K=cover()
assert len(C)==5
def states(a):return [(3,1,2,0)[(a>>(2*g))&3] for g in range(24)]
def encode(s):
    r=k=0
    for i in range(0,24,3):
        for j,w in enumerate(C):
            k+=1
            if avoids(s[i:i+3],w):break
        else:raise AssertionError
        r=r*5+j
    return r.to_bytes(3,'big'),k
def decode(raw):
    r=int.from_bytes(raw,'big')
    w=[]
    for _ in range(8):
        r,j=divmod(r,5)
        w[0:0]=C[j]
    return w
def gate(s):return sum((3,1,2,0)[i]<<(2*g) for g,i in enumerate(s))
def policies(a,old):
    h,k=encode(states(old))
    o,l=encode(states(a))
    return dict(coded=decode(h),oracle=decode(o),prior=[1 if i==0 else 0 for i in states(old)],
        fixed=[0]*10+[1]*7+[2]*7,pack=[0]*24,single=[1]*24,reverse=[2]*24,both=None,native=None),[h.hex(),k,o.hex(),l]
def panels():
    import random
    r=random.Random(187)
    blocks=[r.sample(W,len(W)) for _ in range(8)]
    for j in range(27):
        a=gate(sum((blocks[i][j] for i in range(8)),()))
        yield 'jump',a,0
        yield 'stable',a,0
        if j%2==0:yield 'drift',a^(1<<r.randrange(48)),0
    for _ in range(8):
        a=gate(decode(encode(states(a))[0]))
        yield 'enemy',a,0
    for a in [(1<<48)-1,0x222222222222,0]:
        for loss in [1,(1<<96)-1,0]:
            yield ('loss' if loss else 'restore'),a,loss
if __name__=='__main__':
    print(C,K)
    for s in product(range(4),repeat=3):
        assert avoids(s*8,decode(encode(s*8)[0]))
    print(len(list(panels())))
