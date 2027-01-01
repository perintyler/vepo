import sys,itertools,math
from fractions import Fraction as F
print(sys.version)
lo=0;hi=1
for _ in range(55):
    t=(lo+hi)/2
    if t**3*(1+t)>1:hi=t
    else:lo=t
print('cut and bounds',t,1/3-t**3/12,.25+t**4/12)
states=0
def bounds(n,k):
    g=F(k*(k-1),n*(n-1))
    h=F(k*(k-1)*(k-2),n*(n-1)*(n-2))
    # ideal rank surrogate prior to constant owner and sublinear sweep overhead
    two=F(2*(n+1),3)-g*F(k+1,6)
    three=F(3*(n+1),4)+h*F(k-3,4)
    return two,three
for n in range(4,24):
    for k in range(n+1):
        two=three=0
        for i,j in itertools.permutations(range(1,n+1),2):
            two+=i if max(i,j)<=k else max(i,j)
            states+=1
        for x,y,z in itertools.combinations(range(1,n+1),3):
            three+=max(k,z)
            states+=1
        assert (F(two,n*(n-1)),F(three,math.comb(n,3)))==bounds(n,k)
print('rank states',states)
assert states<=2000000
for n in [16,64,256,1024,10000,1000000]:
    k=round(t*n)
    u,v=bounds(n,k)
    print('N k two three',n,k,float(u/(2*n)),float(v/(3*n)))
# Optimize all monotone discrete catch-up curves by convex dual pointwise.
# On a grid x, lambda*s^2/4 + (1-lambda)*(1-s^3)/3 is minimized at 0 or x.
lam=4*t/(3+4*t)
for J in [16,64,256,1024]:
    cost=0
    for j in range(1,J+1):
        x=j/J
        def obj(s):return lam*(.25+s*s/4)+(1-lam)*(1-s**3)/3
        val=min(obj(i/J) for i in range(j+1))
        assert abs(val-min(obj(0),obj(x)))<1e-12
        cost+=val/J
        states+=j+1
    print('dual',J,cost)
assert states<=2000000
print(states)
