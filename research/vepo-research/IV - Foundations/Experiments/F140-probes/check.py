from fractions import Fraction as Q
from math import comb,exp,log
cost=0
for m in (2,5,16,64):
    for b in (1,m,3*m):
        for p in (Q(1,2),Q(1,16),Q(1,256)):
            cost+=300+40*(m+1)
            assert cost<120000
            law=[comb(m,j)*p**j*(1-p)**(m-j) for j in range(m+1)]
            exact=sum(w*Q(m-j,m)**b for j,w in enumerate(law))
            # finite balanced assignment with h copies per color
            h=64
            finite=sum(w*Q(comb((m-j)*h,b),comb(m*h,b)) for j,w in enumerate(law))
            assert finite<=exact and exact-finite<=Q(comb(b,2),m*h)
            if b==1:
                assert exact==finite==1-p
            q=float(p)
            a,z=0.,q
            for _ in range(64):
                x=(a+z)/2
                t=b/(m*(1-x))
                if x*(1-q+q*exp(-t))>q*exp(-t):
                    z=x
                else:
                    a=x
            t=b/(m*(1-x))
            upper=exp(b*log(1-x)+m*(t*x+log(1-q+q*exp(-t))))
            assert 1-4*t*x-1e-10<=float(exact)/upper<=1+1e-10
            if m==b:
                print(m,p,'balanced',float(finite),'binomial',float(exact),'tangent',upper)
print('charged',cost)
