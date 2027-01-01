from math import comb,prod,exp,pi,sqrt,gamma
from itertools import combinations,product
from fractions import Fraction as F
from collections import Counter
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n

def moment(n):
    # All edge choices except the last star uniquely fix that star by parity.
    edges=list(combinations(range(n-1),2))
    deg=[0]*n
    hist=Counter()
    for i in range(1<<len(edges)):
        charge(n+4)
        if i:
            a,b=edges[(i&-i).bit_length()-1]
            change=1 if (i^(i>>1))&(i&-i) else -1
            deg[a]+=change
            deg[b]+=change
        full=[x+x%2 for x in deg[:-1]]
        full.append(sum(x%2 for x in deg[:-1]))
        assert all(0<=x<n and x%2==0 for x in full)
        hist[sum(full)//2]+=prod(comb(x,x//2) for x in full)
    return hist
def direct(c):
    classes=Counter()
    for values in product(range(5),repeat=6):
        charge(6)
        sums=[0]*4
        codes=[]
        for (i,j),x in zip(combinations(range(4),2),values):
            if x:
                a,b=divmod(x-1,2)
                sums[i]+=a
                sums[j]+=b
                codes.append(a^b)
            else:
                codes.append(-1)
        classes[tuple(codes),tuple(sums)]+=1
    counts=Counter()
    for (code,_),r in classes.items():
        charge(1)
        counts[6-code.count(-1)]+=r*r
    return sum(v*F(c,16)**e*F(4-c,4)**(6-e) for e,v in counts.items())

for n in range(4,8):
    hist=moment(n)
    print('n',n,'terms',sorted(hist.items()))
    for c in (1,2,3):
        mean=sum(w*F(c,4*n)**e for e,w in hist.items())
        if n==4: assert direct(c)==mean
        print(c,'mean',round(float(mean),8))
print('critical amplitude',round(exp(-.75)*gamma(.25)/sqrt(2*pi),8))
print('charged incl replay',units*2)
