from fractions import Fraction as F
from math import factorial
def logbounds(x):
    t=(x-1)/(x+1)
    assert abs(t)<F(9,10)
    m=100
    y=2*sum(t**(2*i+1)/(2*i+1) for i in range(m))
    r=2*abs(t)**(2*m+1)/((2*m+1)*(1-t*t))
    return y-r,y+r
s,l=F(91,100),F(366,100)
c=F(1105,1000)
b=s*logbounds(s/l)[1]
d=b+logbounds(1-s)[1]*(1-s)
assert l-s+s*l-2*c*l+b-2*c*d>0
n=1000
z=logbounds(1-l/n)
h=logbounds(1-s/n)
diff=b+(n-s)*(h[0]-z[1])-s*(n-1)*z[1]-2*c*(d-(n-s)*z[0])
assert diff>0
l=F(1,4)
def series(m):
    return sum((-l)**i/factorial(i) for i in range(m))
lo,hi=series(20),series(21)
a,v=lo*(1+l),hi*(1+l)
assert 0<a<v<1
assert l*((1-hi)*a*a+lo*(1-v)**2)>F(1018,1000)*2*v*(1-a)
print('loss >1.105 limit and n=1000, local limit >1.018')
