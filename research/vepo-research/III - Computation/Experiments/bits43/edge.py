from fractions import Fraction as F
import kernel as m
for d,receipts in [(0,[]),(0,[(0,0)]),(4,[(1,0),(2,0)]),(7,[(32,0),(64,0),(1,0)]),(7,[(1,0),(2,0),(4,0),(32,1),(64,2)])]:
    T=1<<d
    W=min(64,T)
    maps,_=m.sectors(d,receipts,W,True)
    H,S=m.fixed(maps[0],W,T),m.fixed(maps[1],W,T)
    out,stats=m.predicates(d,maps,W,'carry')
    pred=m.fixed(out,W,T)
    assert pred==m.direct(d,H,S)[0]==m.sparse(d,H,S)[0]
    assert 0 in pred
    counts,hits,n=m.totals(maps,out)
    rho=F(1,7)
    m.pay(2*T)
    a=n+sum(F((counts[0] if j==0 else 0)-value)/(1-rho**(1<<j)) for j,value in enumerate(hits))
    b=n+sum(F(int(j==0)-int(u in pred))/(1-rho**(1<<j)) for j,row in enumerate(maps[1:]) for u in m.fixed(row,W,T))
    assert a==b
    print(d,n,counts,hits,str(a))
print('additional charges',50000-m.left)
