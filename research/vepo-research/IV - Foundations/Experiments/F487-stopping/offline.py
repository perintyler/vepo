from fractions import Fraction as F
from math import comb,log

used=0
def solve(d,cap):
    global used
    scales=(4,16,64,256,1024)
    cells=(cap+1)*(cap+2)//2
    assert used+cells*(1+len(scales))<=750000
    used+=cells*(1+len(scales))
    rows=[]
    for n in range(cap+1):
        row=[F(1,2**n*comb(n+d,d))]
        for j in range(n):
            row.append(rows[-1][j]-row[j])
        assert min(row)>0
        rows.append(row)
    out=[]
    for L in scales:
        fixed=F(L,2)
        for n in reversed(range(cap+1)):
            row=rows[n]
            stop=[L*min(x,y) for x,y in zip(row,reversed(row))]
            fixed=min(fixed,n+sum(comb(n,j)*s for j,s in enumerate(stop))/2)
            if n==cap:
                val=stop
            else:
                val=[min(s,row[j]+row[n-j]+val[j]+val[j+1]) for j,s in enumerate(stop)]
        cost=val[0]/2
        assert cost<=fixed
        if L==4:
            assert cost==2 or d>1
        out.append(cost)
        print(d,cap,L,round(float(fixed),4),round(float(cost),4),
              round(float(cost)/(L**.5 if d==1 else log(L)**(2 if d==2 else 1)),4))
    return out
for d in (1,2,4):
    a=solve(d,64)
    b=solve(d,192)
    assert all(x>=y for x,y in zip(a,b))
print('charged incl replay',used*2)
