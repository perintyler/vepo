import math,sys
from math import log,exp,expm1,log1p,ceil
print(sys.version)
cells=hist=0
B=1
pstar=.4102454876985416
def rate(a):return a*expm1(1/a)
lo,hi=.01,10
for i in range(60):
    a=(lo+hi)/2
    if rate(a)>1+B*pstar:lo=a
    else:hi=a
print('threshold a',a)
# Use log-priorities so extremely small probabilities remain stable
def ratio(m,G):
    global cells
    c=0.;x=0.
    for p in G:
        cells+=1
        assert cells<=2000000
        c+=m*(p-x)*exp((m-1)*log1p(-x))
        x=p
    return c+m*exp(m*log1p(-pstar))
for T in [20,60,160]:
    N=round(exp(T))
    for a in [1,1.5,3]:
        R=round(a*T)
        d=ceil(math.sqrt(T))
        slots=R-d-2
        start=1/(N*T)
        step=log(pstar/start)/slots
        G0=set(pstar*j/d for j in range(1,d))|{pstar}
        samples=[1,2,3,4,8,16,round(exp(T/3)),round(exp(.8*T)),N]
        stats=[0]*len(samples)
        for i in range(64):
            G=sorted(G0|{start*exp((k+(i+.5)/64)*step) for k in range(slots)})
            assert len(G)<=R and max(G)==pstar
            for j,m in enumerate(samples):stats[j]+=ratio(m,G)/64
        print('T,a,max,active_m,giant,phase,limit',T,a,max(stats),samples[stats.index(max(stats))],stats[-1],expm1(step)/step,max(1+B*pstar,rate(a)))
# Expected unhit mass on log grid including rounding to integers.
for T in [60,160,400]:
    L=math.sqrt(T)
    for j in range(11):
        p=exp(-(2*L+(T-4*L)*j/10))
        M=0
        for i in range(4096):
            hist+=1
            assert hist<=2000000
            s=ceil(exp(L+(T-2*L)*(i+.5)/4096))
            M+=s*p*exp((s-1)*log1p(-p))*(T-2*L)/4096
        print('T rank integral',T,j,M)
        assert abs(M-1)<.01
print('cells hist',cells,hist)
