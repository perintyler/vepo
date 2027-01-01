import sys
from fractions import Fraction as Q
print(sys.version)
def calc(c,g):
    assert 0<c<=g<1
    single=Q(1,4)+c*c/12
    multi=Q(1,4)+g*g/12-c*(2-3*g*g+g**3)/24
    corr=Q(1,4)+g*g/12-c*(1-g*g)/12
    easy=Q(1,4)+(g-c)*g**3/12
    bonus=[(1-c)**(n+1)/(n+1)+(g-c)*(1-(1-c)**n-(n*c*(1-c)**(n-1) if n else 0)) for n in range(5)]
    tail=(g-c)*(1-(1-c)**5-5*c*(1-c)**4)
    bonus.append(tail)
    hard=Q(1,3)-(c+min(bonus))/9
    return max(single,multi,corr,easy,hard),(single,multi,corr,easy,hard),bonus
best=(1.,)
cases=0
for i in range(350,551):
    for j in range(i,881):
        x=calc(i/1000,j/1000)
        cases+=1
        best=min(best,(x[0],i,j))
print(best)
_,a,b=best
for i in range(10*a-15,10*a+16):
    for j in range(10*b-15,10*b+16):
        x=calc(i/10000,j/10000)
        cases+=1
        if x[0]<best[0]:best=x[0],i,j,10000
print(best)
c,g=Q(best[1],best[-1] if len(best)==4 else 1000),Q(best[2],best[-1] if len(best)==4 else 1000)
z=calc(c,g)
print(c,g,z[0],list(map(float,z[1])),list(map(float,z[2])))
print(cases)
