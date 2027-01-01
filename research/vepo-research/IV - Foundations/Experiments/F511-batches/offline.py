from math import log,exp
units=0
def charge(u):
    global units
    assert units+u<=750000
    units+=u
def L(u):
    return max(1.,log(u))
def schedule(k,b):
    a=[k]
    while len(a)<b and a[-1]>1:
        a.append((a[-1]-1).bit_length())
    return a[::-1]
def cost(a):
    return a[0]+sum((v-u)*2*exp(-25*u/8) for u,v in zip(a,a[1:]))
for k in [*range(1,1025),2**16,2**64,2**1000]:
    vals=[]
    it=k
    for b in range(1,9):
        charge(1+3*b)
        a=schedule(k,b)
        assert len(a)<=b and a[-1]==k and all(u<v<=2**u for u,v in zip(a,a[1:]))
        d=cost(a)
        assert d<=16*it+1
        # lower proof thresholds. Track factors without exponentiating.
        m=float(k)
        vals.append(round(d,4) if d<1e6 else 'large')
        for j in range(b-1):
            if m<exp(16):
                m=None
                break
            m=log(m)/16
        if m is None:
            assert it<=32
        else:
            assert it<=32*m
        it=L(it)
    if k in [1,2,3,16,64,1024,2**16,2**64,2**1000]:
        print(k.bit_length(),vals)
# Exact dyadic path stresses for adversarial two-batch rules.
# Sum all n incl n smaller than first width. Use both one-sided and reflection policies.
from math import comb,sqrt
best=0
for t in (1,2,4,8,16):
    for r in range(t+1):
        for both in (0,1):
            for z in (2,8,32):
                for m in (1,2,4,8,16,32,64,128):
                    c=s=0.
                    for i in range(t+1):
                        charge(12)
                        a=i*2-t
                        u=z*t if (abs(a) if both else a)>=r else t
                        c+=comb(t,i)*2**(-t)*u
                        for j in range(1,10):
                            n=2**j
                            if u>=m*n:
                                q=.5+.5/sqrt(n)
                                s+=n*comb(t,i)*q**i*(1-q)**(t-i)
                    best=max(best,s*L(m)/c)
print("stress",round(best,6))
assert best<8
print("units",units)
