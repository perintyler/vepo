from itertools import product
from fractions import Fraction as Q
ops=0
def step():
    global ops
    assert ops<175000
    ops+=1
for m in range(1,7):
    peak=0
    # Nondecreasing selected thresholds, with zero denoting a skipped pair.
    def check(i,seq):
        global peak
        if i==m+1:
            step()
            for u,y in enumerate(seq,1):
                assert y<=2*m+u+3*seq[u:].count(0)+2
            assert sum(seq)<=sum(2*m+j for j in range(1,m+1))+2*m
            peak=max(peak,sum(seq))
            return
        check(i+1,seq+[0])
        lower=max(seq,default=0)
        for y in range(max(2*m+1,lower),3*m+1):
            if y==lower and any(y>=2*m+j and (y-2*m-j)%3==0
                              for j in range(len(seq)-seq[::-1].index(y),i)):continue
            check(i+1,seq+[y])
    check(1,[])
    print('pairs',m,peak,ops)
for n in range(1,6):
    for H in product(range(n+1),repeat=n):
        step()
        # Force a decreasing threshold from right to left, skipping paid rows.
        y=n
        upgrades=[]
        for i in reversed(range(n)):
            if H[i]>=y:y-=1
            else:upgrades.append((i,y))
        assert all(not any(H[j]>=v for j in range(i,k+1))
                   for (k,u),(i,v) in zip(upgrades,upgrades[1:]) if u==v)
        assert sum(max(y0,h) for h,y0 in zip(H,[(n+i)/2 for i in range(n)]))>=.75*n*n-n
print('heights',ops)
x=Q(82,100)
t=Q(8,100)
print('dichotomy',Q(3,4)+t*(1-x)/2-t*t/4,x-x*t+t*t/2)
