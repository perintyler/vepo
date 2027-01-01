from math import log,log1p,exp
def ent(x,y=1):
    return x*log(x/y) if x else 0.
def calc(s,l,n=None):
    if n:
        a=-n*log1p(-l/n)
        b=-(n-1)*log1p(-l/n)
        d=ent(s,l)+ent(1-s)+(1-s)*a+s*b
        t=ent(s,l)+(n-s)*(log1p(-s/n)-log1p(-l/n))+s*b
    else:
        d=l+ent(s,l)+ent(1-s)
        t=l-s+ent(s,l)+s*l
    return t/(2*d)
def event(l):
    return l*(-exp(-l)+1)/(2*(l-log1p(l)))
charge=101*1000*2+1000*2+100
assert charge<250000
print('fair:',3*log(8/5)/(2*log(2)))
print('Poisson events:',max((event(i/100),i/100) for i in range(1,1001)))
r,s,l=max((calc(j/100,i/100),j/100,i/100) for j in range(101) for i in range(1,1001))
print('tilted:',r,s,l)
for n in [12,100,1000,10000,1000000]:
    print(n,calc(s,l,n))
print('charged',charge)
