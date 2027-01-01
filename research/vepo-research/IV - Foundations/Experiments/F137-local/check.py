from math import comb
from fractions import Fraction as F
n=8
charge=2**n*2*n*(n+2)+2**n*4*(n+2)
assert charge<100000
laws={}
for mask in range(1<<n):
    on=[mask>>i&1 for i in range(n)]
    adj=sum(on[i]*on[i-1] for i in range(n))
    invalid=any(on[i]*on[i-1]*on[i-2] for i in range(n))
    dist=[F(0)]*(n+1)
    if invalid:
        dist[n]=1
    else:
        singles=sum(on)-2*adj
        for j in range(singles+1):
            dist[adj+j]=F(comb(singles,j),2**singles)
        assert sum(i*x for i,x in enumerate(dist))==F(sum(on),2)
    assert sum(dist)==1
    laws[mask]=[sum(dist[j:]) for j in range(n+1)]
for m,tail in laws.items():
    for i in range(n):
        assert all(a<=b for a,b in zip(tail,laws[m|1<<i]))
for d in [8,32,128,512]:
    q=F(1,d)
    p=1-(1-q)**2
    invalid=F(0)
    for mask in range(1<<n):
        trial=mask|(mask>>1)|((mask&1)<<(n-1))
        if laws[trial][-1]:
            invalid+=q**mask.bit_count()*(1-q)**(n-mask.bit_count())
    assert invalid<=n*p*p
    print('d',d,'p',p,'invalid',float(invalid),'upper',float(n*p*p))
print('charged',charge)
