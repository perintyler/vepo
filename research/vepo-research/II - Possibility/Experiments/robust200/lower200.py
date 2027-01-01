from vector198 import *
from fractions import Fraction as F
from multi193 import solve,replay
from types import SimpleNamespace
def test(p):
    d=Costs(p,W)
    n=29201850157265588224
    h=d.direct
    def table(limit):
        now={(h[1],0,0):(0,0,1)}
        peak=0
        for i,b in enumerate(d.order):
            later={}
            for (t,a,c),(cost,rep,count) in now.items():
                W.charge('propagate',2)
                for j in (0,2):
                    delta,u=d._child(t,i,j)
                    if u==1:continue
                    x=a+int(j>0 and not p[b])
                    y=c+int(not j and not d.succ[b])
                    if max(x,y)>limit:continue
                    key=(u,x,y)
                    r=cost+delta
                    val=rep|(b if j else 0)
                    if key in later:
                        prev,v,num=later[key]
                        later[key]=(min((r,val),(prev,v))+(num+count,))
                    else:later[key]=(r,val,count)
                    if len(later)+len(now)>250000:raise OverflowError("table")
            peak=max(peak,len(later)+len(now))
            now=later
        return {(a,c):row for (t,a,c),row in now.items()},peak
    rows,peak=table(len(p))
    assert sum(num for _,_,num in rows.values())==n
    lower=min(max(a,b) for a,b in rows)
    W.charge("boundary",len(rows)**2)
    border=[(a,b) for a,b in rows if not any((i,j)!=(a,b) and i<=a and j<=b for i,j in rows)]
    bound=F(lower)
    for i,j in border:
        for l,m in border:
            if i<j and l>m:bound=min(bound,F(j*l-i*m,j-i+l-m))

    ties=sum(count for (i,j),(v,z,count) in rows.items() if max(i,j)==lower)
    u=sum(p)
    worst=894378800024156922368-818183314416305715712
    assert worst<n*bound
    g=SimpleNamespace(pred=p,succ=d.succ,universe=u)
    i,j,z=min((i,j,z) for (i,j),(_,z,_) in rows.items() if max(i,j)==lower)
    for t,c in ((0,i),(u,j)):
        path=solve(g,z,t,u,W)
        assert len(path)==c and replay(g,z,path)==t
        print(t,path)
    print(n,lower,ties,z,bound,peak,len(rows),border,W)
test(next(inputs())[1])
