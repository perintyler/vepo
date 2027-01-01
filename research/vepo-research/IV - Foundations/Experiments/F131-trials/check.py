from fractions import Fraction as F
from math import comb
cost=0
def below(b,p,t):
    global cost
    cost+=4*t
    assert cost<=210000
    a,d=p.numerator,p.denominator
    return F(sum(comb(b,i)*a**i*(d-a)**(b-i) for i in range(t)),d**b)
for n,eps,b,t in [(16,F(1,32),128,2),(8,F(1,128),2048,12)]:
    q=F(1,2**n)
    overflow=below(4*b,F(1,2),b)
    false_alarm=1-below(b,q,t)+overflow
    miss=below(b,eps,t)
    assert max(false_alarm,miss)<F(1,4)
    print(n,eps,b,t,'per million rounded up',*[ -((-x*10**6)//1) for x in (false_alarm,miss,overflow)])
    lam=(eps-q)/(F(1,2)-q)
    assert 0<lam<=1
    for j in range(1,n+1):
        cost+=20
        assert cost<220000
        r=F(1,2**j)
        assert (1-lam)*r+lam/2>=eps
        assert lam**2*(2**(j-1)-1)<=8*2**j*(eps-q)**2
# Hidden exact pair-matched law at n=7, weight four or zero
w=[F(1,8)]+[F(0)]*3+[F(7,8)]+[F(0)]*3
for j in range(3):
    assert sum(x*comb(i,j)*comb(7-i,2-j) for i,x in enumerate(w))==F(comb(7,2)*comb(2,j),4)
print('charged',cost+100)
