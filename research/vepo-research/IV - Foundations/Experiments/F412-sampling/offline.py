from fractions import Fraction as F
units=0
def charge(k):
    global units
    assert units+k<=600000
    units+=k
for N in (2,3,7,16,31,97):
    charge(10*N*N)
    h=F(1,32*N)
    x=[F(1,4)+(4*i+2)*h for i in range(N)]
    for i,t in enumerate(x):
        f=lambda z:max(z,t)
        row=[(f(y-h)+f(y+h)-2*f(y))/4 for y in x]
        assert row[i]==h/4==sum(row)
        assert min(row)>=0
        assert t+(1-t)==1 and ((t+h)+(t-h))/2==t
    for t,u in zip(x,x[1:]):
        assert u-t==4*h
        assert (u-t)**2/(u*(1-u))<=F(1,8*N*N)
for N in (2,3,7,31,64,1024,2**32,2**128):
    h=F(1,32*N)
    mu=h/4
    m=N
    risk=0
    spent=0
    j=0
    while m>1:
        charge(8)
        j+=1
        reps=4*(j+2)/mu**2
        spent+=m*reps
        risk+=F(1,2**(j+2))
        m=(m+1)//2
    assert risk<=F(1,4)
    reps=8*((N-1).bit_length()+3)/mu**2
    assert F(N,2**((N-1).bit_length()+3))<=F(1,8)
    assert spent*mu**2/N<60
    print(N,j,'adaptive and fixed units of N/mu²',float(spent*mu**2/N),float(reps*mu**2))
print('including replay',units*2)
