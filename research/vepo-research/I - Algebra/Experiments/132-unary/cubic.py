from itertools import product,combinations
from collections import Counter
C=Counter()
for m in range(1,5):
    pairs=list(combinations(range(m),2))
    n=2*m+len(pairs)+1
    words=list(product((0,1),repeat=m))
    data=list(product((0,1),repeat=n))
    def lift(a,b,s):
        return a+b+tuple(a[i]*a[j] for i,j in pairs)+(s,)
    def coeffs(v):
        row=list(v)
        for j in range(n):
            for i in range(len(row)):
                if i>>j&1:row[i]-=row[i^(1<<j)]
        return max(i.bit_count() for i,x in enumerate(row) if x)
    cache=[]
    for x in data:
        a,b=x[:m],x[m:2*m]
        D=sum(u!=v for u,v in zip(a,b))
        cost=(D-1)**2
        for (i,j),z in zip(pairs,x[2*m:-1]):
            cost+=8*(z-a[i]*a[j])*b[i]*b[j]+9*(a[i]*a[j]-2*a[i]*z-2*a[j]*z+3*z)
        cache.append((cost,D))
    assert coeffs([c for c,d in cache])<=3
    W={lift(a,b,s) for a,b,s in product(words,words,(0,1)) if sum(u!=v for u,v in zip(a,b))==1}
    assert W=={x for x,(c,d) in zip(data,cache) if c==0}
    for u in words:
        vals=[(m+1)*c+(D-1)*(m+1-sum(a!=v for a,v in zip(x,u))-(1-x[-1]))
              for x,(c,D) in zip(data,cache)]
        assert min(vals)==0 and coeffs(vals)<=3
        assert {x for x,v in zip(data,vals) if v==0}==W|{lift(u,u,1)}
        C.update(targets=1,profiles=len(vals))
    for u,v in combinations(words,2):
        i=next(j for j in range(m) if u[j]!=v[j])
        def flip(a):return a[:i]+(1-a[i],)+a[i+1:]
        y,z=lift(u,flip(u),1),lift(v,flip(v),1)
        assert y in W and z in W
        assert [a+b for a,b in zip(y,z)]==[a+b for a,b in zip(lift(u,u,1),lift(v,v,1))]
        C.update(midpoints=1)
print(C)
