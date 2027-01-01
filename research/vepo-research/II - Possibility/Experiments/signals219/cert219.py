from test219 import *
def aggregate(n,labels,J,R,bases,w):
    tests=[labels[b.bit_length()-1]for b in bits(J)]
    k=len(tests)
    if k>12:raise OverflowError("cell limit")
    T=1<<k
    prohibit=[0]*T
    for i,j in enumerate(tests):
        for a in range(1<<i):prohibit[a|(1<<i)]=prohibit[a]|j
    def invert(row):
        for i in range(k):
            h=1<<i
            for j in range(T):
                if not h&j:row[j]-=row[j|h]
        assert min(row)>=0
        return row
    common=[1<<(n-z.bit_count())for z in prohibit]
    rows=[invert(common.copy())]
    for x in bases:
        fees=Counter()
        for a,b,c,y,_ in R:fees[b if x&y else a]+=c
        w.charge("prices",T*len(fees))
        row=[sum(c*(m-(1<<(n-(p|z).bit_count())))for p,c in fees.items())for z,m in zip(prohibit,common)]
        rows.append(invert(row))
    w.charge("inversion",T*k*len(rows)//2)
    assert sum(rows[0])==1<<n
    return {T-1-z:(m,min(range(len(bases)),key=lambda i:rows[1+i][z]),min(v[z]for v in rows[1:]))for z,m in enumerate(rows[0]) if m}

if __name__=='__main__':
    for t,n,g,R,(v,u,ind,old,new) in fixtures():
        w=Work()
        bases,labels,J=sample(t,n,g,R,w)
        if J.bit_count()>12:continue
        cells=aggregate(n,labels,J,R,bases,w)
        gap=sum(z[2]for z in cells.values())-sum(v)-sum(ind)
        assert gap>=0
        print("cells",t,J,len(cells),gap,w['prices'],w['inversion'],[(s,r[1])for s,r in cells.items()])
