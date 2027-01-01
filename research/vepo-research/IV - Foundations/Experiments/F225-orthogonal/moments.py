from itertools import product,combinations
from math import log,log1p,exp,ceil
ops=0
for T in (4,5):
    b=3
    M=9
    r=3
    h=ceil(T/r)
    A=1.5**r
    lam=.25*log(b)
    total=4**T
    panels=list(combinations(range(M),b))
    actual=stopped=mass=0
    menu=[0.]*len(panels)
    unions=[0.]*len(panels)
    assert ops+total*(1+len(panels)+T**h)<=210000
    ops+=total*(1+len(panels)+T**h)
    for hist in product(range(4),repeat=T):
        L=[1]*M
        Y=[1]*M
        N=[0]*M
        selected=[]
        for t,z in enumerate(hist):
            P=sorted(range(M),key=lambda i:(-L[i],(i+t*b)%M))[:b]
            selected.append(P)
            for j,i in enumerate(P,1):
                factor=1.5-((z&j).bit_count()%2)
                Y[i]*=factor
                if N[i]<r:
                    L[i]*=factor
                    N[i]+=1
        actual+=sum(n*y for n,y in zip(N,Y))
        stopped+=sum(n*y for n,y in zip(N,L))
        for panels_run in product(selected,repeat=h):
            U=set().union(*panels_run)
            mass+=sum(L[i] for i in U)
        for j,P in enumerate(panels):
            s=sum(L[i] for i in P)
            menu[j]+=exp(lam*log((b+s)/(2*b)))
            unions[j]+=exp(lam*(s-b)/(b*A))
    assert actual==stopped<=2*r*mass/T**h
    assert max(menu)/total<=exp((exp(lam)-1-lam)*r*A*A/b)
    assert max(unions)/total<=exp((exp(lam)-1-lam)*r/(4*b))
    print(T,ops,actual/total,mass/(T**h*total),max(menu)/total,max(unions)/total)
