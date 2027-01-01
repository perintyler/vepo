from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import log
from collections import defaultdict
units=0
def charge(n):
    global units
    assert units+n<=600000
    units+=n
@cache
def lik(w,t):
    # orientation mix via symmetric polynomial update
    z=Q(1)
    o=Q(0)
    for x in w:
        z,o=z+x*t*o,o+x*z
    return z
@cache
def prob(w,s):
    r=Q(1,2)**len(w)
    return r*(1+s*sum(n*(lik(w,Q(1,n))-1) for n in (2,4,8,16)))
def schedule(u,v,mode):
    words=[(),()]
    i=0
    for j in range(len(u)):
        x=(u,v)[i][len(words[i])]
        words[i]+=(x,)
        if mode==1:
            i=1-i
        elif mode==2:
            i=(i+int(x>0))%2
        elif mode==3:
            i=int(abs(sum(words[0]))>abs(sum(words[1]))) if j>0 else 1
    return tuple(words)
a,b=Q(1,256),Q(3,512)
for mode in range(4):
    W=list(product((-1,1),repeat=6))
    mass=defaultdict(Q)
    leaves=[defaultdict(Q),defaultdict(Q)]
    for u,v in product(W,repeat=2):
        charge(12)
        w=schedule(u,v,mode)
        mass[w]+=prob(u,a)*prob(v,a)
        # Collect induced leaves once per distinct opposite tape below
    for i in (0,1):
        for v in W:
            charge(128)
            for w in {schedule(u,v,mode)[i] if i==0 else schedule(v,u,mode)[i] for u in W}:
                leaves[i][w]+=prob(v,a)
    g=l=0.
    assert sum(mass.values())==1
    for (u,v),z in mass.items():
        charge(1)
        assert prob(u,a)*prob(v,a)==z
        g+=float(z)*log(z/(prob(u,b)*prob(v,b)))
    control=0
    for d in leaves:
        for s in (a,b):
            assert sum(prob(w,s)*r for w,r in d.items())==1
        for w,r in d.items():
            charge(8)
            l+=float(r*prob(w,a))*log(prob(w,a)/prob(w,b))
        f=lambda w: Q(1,2)**len(w)
        for t in (Q(1,64),Q(1,8)):
            v=sum(r*f(w)*(lik(w,t)-1)**2 for w,r in d.items())
            c=sum(r*f(w)*len(w) for w,r in d.items())
            assert v<=16*t*t*6*c
            if c:
                control=max(control,v/(6*c*t*t))
    assert abs(g-l)<1e-13
    print(mode,round(g,12),round(l,12),round(float(control),6))
print('units',units)
