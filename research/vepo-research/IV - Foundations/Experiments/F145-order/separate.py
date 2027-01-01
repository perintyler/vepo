from itertools import product
from fractions import Fraction as F
charge=2*sum(n**3 for n in range(2,13))+sum(n*n*2**n for n in range(3,9))+sum(3*(3*m//2)*m*m*8*3 for m in (2,4,6,8))
assert charge<180000
print('charge',charge)
for n in (2,3,6,12):
    # n routers each with n trials, each trial reads router then shifted target
    for r,v,j in product(range(n),repeat=3):
        assert sum((t+v)%n==j for t in range(n))==1
    print('router',n,'static',F(n,2),'order',1,'reversed pairs uniform',2)
for n in range(3,9):
    for x in product((0,1),repeat=n):
        loads=[0]*n
        for r in range(n):
            loads[r]+=1
            if x[r]:
                for t in range(1,n):
                    j=(r+t)%n
                    loads[j]+=1
                    if x[j]:
                        break
        assert max(loads)<=2
        if sum(x)==1:
            assert min(loads)==1 and sum(loads)==2*n-1
    print('circle',n,'static',F(n,2),'order',n,'first skip tiling',0)
for m in (2,4,6,8):
    routers=3*m//2
    # one router's possible contributions to one target group, enumerate independently
    for r,v,j in product(range(routers),range(m),range(m)):
        selected=[t for t in range(m) if (t+v)%m==j]
        assert len(selected)==1
        for x in product((0,1),repeat=3):
            loads=[0]*3
            for i in range(3):
                loads[i]+=1
                if x[i]==0:
                    loads[(i+1)%3]+=1
                    if x[(i+1)%3]:
                        loads[(i+2)%3]+=1
            assert max(loads)<=2
    print('layered',m,'static',F(routers),'router first and target uniform',3,'residual after routing',F(3,2))
