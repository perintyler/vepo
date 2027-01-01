from math import comb,factorial,log2,log
from collections import Counter
from itertools import combinations
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n
def h(p):
    return -p*log2(p) if p else 0
def C(n,k): return comb(n,k) if 0<=k<=n else 0
def measure(d,m):
    n=d*m
    entropy=marginal=0
    for t in range(n):
        den=comb(n,t)
        check=0
        for r in range(d):
            charge((m+1)*(m+4)//2)
            binmom=[comb(m,j)*comb(d,r)**j*C(n-j*d,t-r*j) for j in range(m+1)]
            mass=[sum((-1)**(j-k)*comb(j,k)*binmom[j] for j in range(k,m+1))
                  for k in range(m+1)]
            assert min(mass)>=0 and sum(mass)==den
            for k,w in enumerate(mass):
                if w: entropy+=w/den*h((d-r)*k/(n-t))
            check+=binmom[1]*(d-r)
            marginal+=h(binmom[1]*(d-r)/(den*(n-t)))
        assert check==den*(n-t)
    minimum=log2(factorial(n))-m*log2(factorial(d))-d*log2(factorial(m))
    assert minimum<=entropy+1e-8 and entropy<=marginal+1e-8
    print(d,m,*(round(x/n,6) for x in (minimum,entropy,marginal)),round(marginal-entropy,6))
    return entropy

def brute(s,d):
    charge(1)
    if not s:
        yield {}
        return
    for a in combinations(s[1:],d-1):
        for rest in brute(tuple(i for i in s[1:] if i not in a),d):
            yield rest|{x:i for i,x in enumerate((s[0],*a))}

for d in range(2,7):
    advice=log2(d)-log2(factorial(d))/d
    limit=(d-1)/(2*log(2))-sum(log2(comb(d-1,j)) for j in range(d))/d
    print('limits',d,round(advice,6),round(limit,6))
    assert limit>advice
    for m in (2,4,8,16):
        entropy=measure(d,m)
        if m==2:
            n=d*m
            hist=Counter(tuple(w[i] for i in range(n)) for w in brute(tuple(range(n)),d))
            assert abs(entropy-sum(h(v/hist.total()) for v in hist.values()))<1e-8
print('charged incl replay',2*units)
