from math import exp, log,log1p,expm1
b=1.6605614233975
constant=.3063349126645
used=0
for j in (1,2,4,8,12,16,24,32,48):
    assert used+20*(j+1)<=20000
    used+=20*(j+1)
    B=b*2**j
    A=B**3
    T=C=0
    # bottom-up survival, field at each generation
    survive=1
    for i in range(j+1):
        a=b*2**i-1
        down=0 if i==0 else (b*2**(i-1)-1)**2
        up=A if i==j else a*a
        length=log((up+a)/(down+a))
        assert length>0
        T+=length
        C+=length*2**(j-i)
        chance=exp(-length)*survive
        assert abs(chance*(up+a)/a-1)<1e-12
        survive=chance*(2-chance)
    W=-log1p(-chance)
    formula=log(A+B-1)+sum(2**(j-i)*log(b*2**i-1) for i in range(1,j))
    assert abs(C-formula)<1e-10*C
    assert abs(T-(log(A+B-1)-log(b)+sum(log1p(-1/(b*2**i)) for i in range(1,j))))<1e-10
    print(j,round(T,5),round(C/B,10),round(exp(T)*W/C,12))
    if j==48:assert abs(exp(T)*W/C-constant)<1e-11
print("charged",used)
