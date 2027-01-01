from itertools import product
from functools import cache
ops=0
for q,d,extra in ((3,2,0),(3,2,1),(4,2,0),(4,2,2),(5,2,0),(4,3,0)):
    m=q*d+extra
    assert ops+(1<<m)*q<=70000
    ops+=(1<<m)*q
    W=[(j,i%q) for j in range(d) for i in range(q+extra*(j==0))]
    prev=[sum(1<<u for u,(i,x) in enumerate(W) if y!=x and (i!=j or u<v)) for v,(j,y) in enumerate(W)]
    @cache
    def height(S):
        if not S:return 0
        sources=sum(1<<i for i,p in enumerate(prev) if S>>i&1 and not p&S)
        return min(m+1,1+height(S^sources)) if sources else m+1
    @cache
    def solve(S,R):
        if not S:return 0
        if R==1:return height(S)
        v=m+1
        anchor=S&-S
        t=S
        while t:
            if t&anchor and height(t)<v:v=min(v,height(t)+solve(S^t,R-1))
            t=(t-1)&S
        return v
    answer=[solve((1<<m)-1,R) for R in range(1,q+1)]
    assert answer[:d-1]==[m+1]*(d-1)
    assert answer[d-1:-1]==[m-(R-d)*(d-1)-min(extra,R-d) for R in range(d,q)]
    assert answer[-1]==q
    print(q,d,m,answer,ops)
