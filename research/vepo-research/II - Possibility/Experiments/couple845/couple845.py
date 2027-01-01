from ablate838 import cases,json,Path
from fractions import Fraction as Q
from effect_compile import signed,labels,holds,simplify_units
from effect_spectrum import Budget
from heapq import heappush,heappop
from itertools import groupby
E=Path(__file__).parent
tags=['both','caller','provider','base','reverse','constant']

def match(X,Y,ab,ba,cap):
    # Upper bound on matches for any given statuses, with unused mass allowed.
    pending=[]
    items=iter(sorted(X.items()))
    d,n=next(items,(None,0))
    s=0
    for f,m in sorted(Y.items()):
        while d is not None and d-ba<=f:
            heappush(pending,(min(d+ab,cap-d),n))
            d,n=next(items,(None,0))
        while pending and m:
            last,count=heappop(pending)
            if last<f:continue
            v=min(count,m)
            s+=v;m-=v
            if count>v:heappush(pending,(last,count-v))
    return s

def widths(args,x2):
    x,B,F,D,K=args
    obs={j:q for j,(p,q,v) in enumerate(K)}
    w=Budget()
    def bound(x,y):
        pin,_=simplify_units(sorted(set(B)|signed(obs,labels(x,obs))),w)
        assert all(holds(x,t) for t in pin)
        return len(x)-sum(holds(y,t) for t in pin)
    return bound(x,x2),bound(x2,x),2*len(x)-sum(x[i]!=x2[i] for i in x),dict(w)

def load():
    out={}
    for name in ['ablate838','rectangle844']:
        file=E.parent/name/'main.log'
        assert file.stat().st_size<=25000000
        for r in map(json.loads,file.read_text().splitlines()):
            if 'outer' not in r:continue
            out[r['key'],r['tag'],r['j']]={int(d):(n,int(r['outer'][d][0]<r['outer'][d][3])) for d,n in r['counts'].items()}
    assert len(out)==72
    return out

def metrics(X,common):
    n=sum(k for k,b in X.values())
    assert n.bit_length()<=8192
    return [Q(sum(X[d][1] for d in common),len(common)),Q(sum(b for k,b in X.values()),len(X)),Q(sum(k*b for k,b in X.values()),n),Q(sum(X[d][0] for d in common),n)]

def coupled(X,Y,w):
    a,b,cap,_=w
    n=sum(k for k,v in X.values())
    assert n==sum(k for k,v in Y.values()) and len(X)*len(Y)<=2000000
    def part(S,t):
        return {d:k for d,(k,v) in S.items() if t==v or t==2}
    assert match(part(X,2),part(Y,2),a,b,cap)==n
    # Every unmatched positive must flow to a negative on the other side.
    p,q=part(X,1),part(Y,1)
    mx=match(p,q,a,b,cap)
    mn=max(0,sum(p.values())+sum(q.values())-n)
    loss=sum(p.values())-mx
    gain=sum(q.values())-mx
    return list(map(lambda v:Q(v,n),[loss,gain,loss+gain,abs(loss-gain),sum(p.values())+sum(q.values())-2*mn]))

if __name__=='__main__':
    out=load()
    for k,g in groupby(cases(),lambda x:x[0]):
        (_,j,args),(_,i,new)=g
        assert j==0 and i==1
        w=widths(args,new[0])
        common=set.intersection(*(set(x) for (a,t,b),x in out.items() if a==k))
        for t in tags:
            X,Y=[out[k,t,j] for j in [0,1]]
            m=[metrics(x,common) for x in [X,Y]]
            c=coupled(X,Y,w) if t in ['provider','base'] else None
            print(json.dumps(dict(key=k,tag=t,width=w,metrics=m,pair=c),default=str))
