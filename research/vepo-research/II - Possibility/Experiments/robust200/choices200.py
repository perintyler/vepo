from vector198 import *
from fractions import Fraction as F
def policy(p):
    d,h,vals,stats=score(p)
    n,total,k,z,opt,old,new,direct,worst=vals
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
    reg,a,b,u,rep=min((max(a*n,b*n,u),a,b,u,z) for (a,b),(u,z,_) in rows.items())
    limit=reg//n
    if worst-opt<=reg:
        ties=sum(count for (a,b),(_,_,count) in rows.items() if max(a,b)<=limit)
    else:
        current={(h[1],0,0,reg):1}
        for i,bit in enumerate(d.order):
            following=Counter()
            for (t,x,y,r),cnt in current.items():
                W.charge('tight',2)
                for j in (0,2):
                    delta,v=d._child(t,i,j)
                    m=x+int(j>0 and not p[bit])
                    l=y+int(not j and not d.succ[bit])
                    if v!=1 and max(m,l)<=limit and delta<=r:
                        following[v,m,l,min(r-delta,d.maximum[v])]+=cnt
                        if len(current)+len(following)>250000:raise OverflowError("count")
            current=following
        ties=sum(current.values())
    assert at(d,h,rep)==opt+u and ties>=1
    W.charge("boundary",len(rows)**2)
    border=[(a,b) for a,b in rows if not any((i,j)!=(a,b) and i<=a and j<=b for i,j in rows)]
    bound=F(lower)
    for i,j in border:
        for l,m in border:
            if i<j and l>m:bound=min(bound,F(j*l-i*m,j-i+l-m))
    A=sum(not m for m in p.values())
    C=sum(not m for m in d.succ.values())
    endpoint=min(max(A*n,new-opt),max(C*n,old-opt))
    simultaneous=any(max(i,j)==lower and cost==0 for (i,j),(cost,_,_) in rows.items())
    return n,reg,ties,rep,lower,endpoint,bound,simultaneous,(a,b,u),(len(rows),peak,worst-opt)
if __name__=='__main__':
    for t,p,_ in inputs():
        if t=='021':continue
        try:print(t,policy(p),flush=True)
        except OverflowError as e:print(t,e,flush=True)
    print(W)
