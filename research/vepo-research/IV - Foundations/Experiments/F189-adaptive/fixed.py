from math import comb,log2,log
from itertools import product
from fractions import Fraction as Q
def L(z):return log2(z.numerator)-log2(z.denominator)
def H(p):return -p*log2(p)-(1-p)*log2(1-p) if 0<p<1 else 0
def run(a,b,c,d,kind):
    if kind==2:
        if not a:return (1+(1+c),c*d)
        if b:return 2,1
        return 3+c,c*d
    v,w=(c,d) if kind==0 else (d,c)
    base=1+v
    if v*w:return base,1
    return base+1+b,b*a
steps=0
def tick(n=1):
    global steps
    assert steps+n<500000
    steps+=n
for a,b,c,d in product(range(2),repeat=4):
    for j in range(3):
        tick()
        n,y=run(a,b,c,d,j)
        assert y==(a*b or c*d)
        if (j==2 and b) or (j!=2 and (not b or j==c)):assert n<=3
        if not b and j!=2:assert n<=3
for t in (100,500,2000):
    for e in (t//100,t//20,t//10,t//5,t//4,t//3):
        terms=[]
        for m in range(t+1):
            q=min(e,m)
            tick()
            terms.append(min(Q(comb(t,m)),Q(comb(t,m-q)*2**q,comb(m,q))))
        p,k=max((Q(sum(comb(t-e+3*i,j) for j in range(i+1)),2**(t-e+3*i)),i) for i in range(e//2+1))
        tick((e//2+1)*(e//2+2)//2)
        # Simultaneous coverage by independent schedules for each weight, capped by uncoded patterns.
        bound=sum(terms)*(t+2)*(2*t+2)
        bits=L(bound)/t
        if t==500 and e==25:
            assert bound<2**428 and p< Q(1,2**432)
        print(t,e,round(bits,5),round(-L(p)/t,5),terms.index(max(terms)),flush=True)
print('units',steps)
