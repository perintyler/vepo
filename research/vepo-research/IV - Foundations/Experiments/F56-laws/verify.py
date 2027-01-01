from math import comb, exp, fsum, log, log1p, pi, sin, sqrt, ceil
from itertools import permutations
from fractions import Fraction as Q

used = 5000
def charge(k):
    global used
    used += k
    assert used <= 190000

def H(xs):
    ans = tail = 0
    for x in reversed(xs):
        tail += x
        ans += x / tail
    return ans

for a in ((1,1,2,4,8), (1,2,7,8,14,29), (1,2,4,8,16,32)):
    charge(1)
    h = H(sorted(map(Q,a), reverse=True))
    for b in permutations(map(Q,a)):
        charge(len(a))
        assert H(b) <= h
    for i in range(len(a)):
        charge(len(a))
        assert H(sorted(map(Q,a[:i]+a[i+1:]), reverse=True)) <= h

def definite(m):
    while m:
        charge(len(m)**2)
        assert m[0][0] > 0
        m = [[x-row[0]*y/m[0][0] for x,y in zip(row[1:],m[0][1:])] for row in m[1:]]
for n in range(1,21):
    u = [Q(1,comb(n,j)**2) for j in range(n+1)]
    for s in (0,1):
        size = (n-s)//2+1
        definite([[u[i+j+s] for j in range(size)] for i in range(size)])
print("hazard order and insertion exact, Hankel and shift positive n=1..20",used)

def lse(xs):
    top = max(xs)
    return top + log(fsum(exp(x-top) for x in xs))
def hazard(logs):
    total = 1.
    tail = logs[-1]
    for x in logs[-2::-1]:
        tail = lse([x,tail])
        total += exp(x-tail)
    return total
def stats(n,r,angle):
    charge((n+1)*r+4*(n+1))
    cs = [log(comb(n,j)) for j in range(n+1)]
    laws = []
    for i in range(r):
        p = (i+.5)/r
        if angle:
            p = sin(pi*p/2)**2
        row = [2*(c+j*log(p)+(n-j)*log1p(-p)) for j,c in enumerate(cs)]
        z = lse(row)
        probs = [exp(x-z) for x in row]
        mean = fsum(j*x for j,x in enumerate(probs))
        var = fsum(x*(j-mean)**2 for j,x in enumerate(probs))
        assert var <= n*min(p,1-p)+1e-7
        shift = -z if angle else .5*log(p*(1-p))
        laws.append([x+shift for x in row])
    logs = list(map(lse,zip(*laws)))
    z = lse(logs)
    h = hazard(sorted(logs,reverse=True))
    assert h+1e-7 >= max(hazard(logs),hazard(logs[::-1]))
    assert h <= 1+z-min(logs)+1e-7
    tv = .5*fsum(abs(exp(x-z)-1/(n+1)) for x in logs)
    return tuple(round(x,5) for x in (h,tv,z-min(logs)))
for n in [16,64,256,1024]:
    for r in (1,ceil(sqrt(n/log(n))),int(sqrt(n))):
        print(n,'angle',r,stats(n,r,True))
    print(n,'weighted',int(sqrt(n)),stats(n,int(sqrt(n)),False))
print("charged",used)
