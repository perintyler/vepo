from budget163 import *
def direct(L):
    V=sorted({tuple(z) for label in L for z in label})
    lines={(1,0,0),(0,1,0),(1,1,1)}
    for (a,b,c),(d,e,f) in combinations(V,2):lines.add((a-d-c+f,b-e-c+f,f-c))
    rays=set()
    for (a,b,c),(d,e,f) in combinations(lines,2):
        D=a*e-b*d
        if D==0:continue
        x,y=c*e-b*f,a*f-d*c
        if D<0:x,y,D=-x,-y,-D
        if min(x,y,D-x-y)>=0:
            g=gcd(x,y,D)
            rays.add((x//g,y//g,(D-x-y)//g))
    n=1<<len(L)
    assert len(rays)*n<=40000000
    num=[0]*n
    den=[1]*n
    for p in rays:
        D=sum(p)
        scores=[max(dot(p,z) for z in row) for row in L]
        base=min(scores)
        best=[max(scores)]*n
        for m in range(1,n):
            k=m&-m
            best[m]=min(best[m^k],scores[k.bit_length()-1])
            gap=best[m]-base
            if gap*den[m]>num[m]*D:num[m],den[m]=gap,D
    assert all(q==Fraction(x,y) for (q,p),x,y in list(zip(table(L,Work()),num,den))[1:])
    return len(rays)*(n-1)
for t,row in data.items():
    print(t,direct([r['peaks'] for r in row['plan']['paths']]),flush=True)
