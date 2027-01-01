from fractions import Fraction as F
cost=0
for n in [5,6,8,16,64,128]:
    q=F(1,1<<n)
    for delta in [q,q*q,q**4,F(1,16)]:
        cost+=n*3
        assert cost<10000
        eps=q+delta
        th=delta/(1-(n+1)*q)
        p=1/(2*(1-th))
        s=th+q*(1-th)
        assert p*(1-th)==F(1,2)
        assert th+(1-th)*(1-p)**n>=eps
        assert s-eps==n*q*th
        assert th<=2*delta
        for ell in [1,n//2,n-2]:
            a=2**ell
            h=a*s/(1+th*(a-1))
            assert abs(h-a*eps)<=4*a*(n*q+a*eps)*delta
print('charged',cost)
