from fractions import Fraction as F
units=0
def rank(n,rows):
    global units
    assert units+n*len(rows)<=750000
    units+=n*len(rows)
    basis={}
    for row in rows:
        while row:
            i=min(row)
            if i not in basis:
                basis[i]={u:F(v,row[i]) for u,v in row.items()}
                break
            a=row[i]
            for u,v in basis[i].items():
                row[u]=row.get(u,0)-a*v
                if not row[u]:del row[u]
    return len(basis)
for h in range(2,6):
    allbits=2**(h+1)-1
    V=range(1,allbits)
    rows=[]
    def line(a,b,i):
        for j in range(h):
            if j==i or (i==h and j==0):continue
            z={(a,j):1}
            if b:z[b,j]=-1
            if i==h:
                z[a,0]=-1
                if b:z[b,0]=1
            rows.append(z)
    for i in range(h+1):
        flag=1<<i
        for v in V:
            if not v&flag and v|flag!=allbits:line(v|flag,v,i)
        line(flag,0,i)
        line(allbits^flag,0,i)
    n=len(V)*h
    assert rank(n,rows)==n-1
    X={v:tuple(((v>>j)&1)-(v>>h) for j in range(h)) for v in range(allbits)}
    assert len(set(X.values()))==allbits
    sums={}
    for v,x in X.items():
        for i in range(h):
            sums.setdefault((i,x[:i]+x[i+1:]),{})[v]=1
        sums.setdefault((h,tuple(t-x[0] for t in x)),{})[v]=F(2)**x[0]
    assert rank(allbits,list(sums.values()))==allbits-1
    print('dimension, positions, geometric rows, line rows',h,allbits,len(rows),len(sums))
print('units including replay',units*2)
