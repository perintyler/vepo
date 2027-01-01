from fractions import Fraction as Q
from math import comb,log
ds=[1,2,3,4,5,6,8,10,12,16,20]
units=sum((2*d+4)*(2*d+3)*(6*d+10)+(d+1)**3 for d in ds)
assert units==548446 and units<=700000
def solve(d):
    R=range(d+1)
    p=[[Q(sum(comb(j,k)*comb(d-j,h-k)*3**k*(-1)**(h-k) for k in range(h+1)),7**h*comb(d,h)) for h in R] for j in R]
    rows=[]
    for row in p:
        neg=[-x for x in row]
        rows.extend([row+neg+[Q(1)],neg+row+[Q(1)]])
    m=2*d+2
    rows.extend([[Q(1)]*m+[Q(3**d)],[Q(-1)]*(d+1)+[Q(1)]*(d+1)+[Q(0)]])
    basic=list(range(m,m+len(rows)-1))
    free=list(range(m))
    for step in range(6*d+10):
        cand=[j for j in range(m) if rows[-1][j]<0]
        if not cand:
            break
        j=min(cand,key=lambda j:(rows[-1][j],free[j]))
        i=min((i for i in range(len(basic)) if rows[i][j]>0),
              key=lambda i:(rows[i][-1]/rows[i][j],basic[i]))
        v=rows[i][j]
        a=[t/v for t in rows[i]]
        a[j]=1/v
        for u,row in enumerate(rows):
            if u==i or not row[j]:
                continue
            t=row[j]
            rows[u]=[x-t*y for x,y in zip(row,a)]
            rows[u][j]=-t*a[j]
        rows[i]=a
        free[j],basic[i]=basic[i],free[j]
    val=rows[-1][-1]
    x={i:row[-1] for i,row in zip(basic,rows)}
    f=[x.get(i,0)-x.get(i+d+1,0) for i in R]
    assert val==sum(f)>0 and sum(map(abs,f))<=3**d
    assert max(abs(sum(x*y for x,y in zip(row,f))) for row in p)<=1
    print(d,step,'optimal' if min(rows[-1])>=0 else 'feasible',round(float(1/val)**(1/d),9),[i for i,t in enumerate(f) if t])
    if d<=5:
        print('coefficients',*f)
for d in ds:
    solve(d)
print("geometric control",(3/7)**(log(4/3)/log(12/7))*(1/3)**(log(9/7)/log(12/7)))
print("units",units)
