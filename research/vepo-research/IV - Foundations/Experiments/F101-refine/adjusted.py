from fractions import Fraction as Q
from math import isqrt,comb as C
used=0
def evaluate(n,b,e):
    global used
    assert used+200<=140000
    used+=200
    m=n//2
    cap=Q(1,3) if b==1 else Q(1)
    # j labels from Y-positive half agree with X, t=4j/n-1
    if e:
        rad=Q(95,100)**2*min(cap**2,(1-e)/(n*e))
        v=Q(4*isqrt(int(rad*n**2/16)),n)
    else:v=0
    mu=(Q(1,n-1)+e*v)/(1-e)
    target=(Q(1,n-1)-e*v*v)/(1-e)
    def bracket(x,y):
        a=(mu-x)/(y-x)
        assert 0<=a<=1
        return [(x,1-a),(y,a)]
    l=Q(4*((mu*n)//4),n)
    inner=bracket(l,l+Q(4,n))
    outer=bracket(-Q(2,isqrt(n)),Q(2,isqrt(n)))
    second=lambda d:sum(x*x*p for x,p in d)
    alpha=(target-second(inner))/(second(outer)-second(inner))
    if not 0<=alpha<=1: return 'rounding',alpha
    rows=[(-b,v,e)]
    for d,w in ((inner,1-alpha),(outer,alpha)):
        rows.extend((b,x,p*w*(1-e)) for x,p in d)
    assert sum(p for s,x,p in rows)==1
    assert sum(x*p for s,x,p in rows)==Q(1,n-1)+2*e*v
    peaks=[]
    for size in range(2,5):
        peak=0
        for a in range(2):
            for f in range(size-a+1):
                g=size-a-f
                risk=0
                for s,x,p in rows:
                    j=int((1+x)*n/4)
                    assert Q(4*j,n)==1+x
                    z,o=1-a*(s<0),a*(s<0)
                    for population,k,t in ((m-(b>0),m-j-(b>0 and s<0),f),
                                            (m-(b<0),j-(b<0 and s<0),g)):
                        den=C(population,t)
                        no=Q(C(population-k,t),den)
                        one=Q(k*C(population-k,t-1),den) if t else 0
                        z,o=z*no,o*no+z*one
                    risk+=p*o
                if size==2: assert risk==Q(m,n-1)
                peak=max(peak,risk)
        peaks.append(peak)
    if max(peaks)>Q(m,n-1):return 'unsafe',peaks
    return 'safe'
for n in (256,1024,4096,16384):
    for b in (1,-1):
        for c in (0,Q(1,4),1,Q(9,4),4,9,16,n//4,n//2):
            result=evaluate(n,b,Q(c,n))
            if result!='safe':print(n,b,c,result)
print('charged',used)
