from audit671 import *
from counter672 import Count,Meter
from reduce664 import implications,simplify,encode
from thin672 import eliminate
from preference_cores import simplify_units
def count(p,V,G,D,mode):
    w=Meter()
    U,F,M=encode(V,G,D)
    fixed,rows=simplify_units(sorted(F),w)
    assert fixed is not None
    pin={abs(i):i>0 for i in fixed}
    live=U-pin.keys()
    if mode=='raw':rep={i:i for v in live for i in (v,-v)}
    else:rep=implications(live,rows,w)
    rep[TRUE]=TRUE
    rep[-TRUE]=-TRUE
    for i,b in pin.items():
        rep[i]=TRUE if b else -TRUE
        rep[-i]=-rep[i]
    cnf=simplify(rows,rep)
    seen={abs(rep[i]) for i in U-V}-{TRUE}
    if not D:seen={abs(rep[i]) for i in V}-{TRUE}
    hidden={abs(rep[i]) for i in live}-{TRUE}-seen
    print("partition",p,mode,len(fixed),len(cnf),len(seen),len(hidden),dict(w))
    try:
        if hidden:
            pending,R,history=eliminate(hidden,sorted(cnf),w,200000)
            if pending:raise OverflowError("pivot")
        else:R=sorted(cnf);history=[]
        print("projection",p,mode,len(R),dict(w))
        index=Count(seen,R)
        n=index.root[0]
        print("count",p,mode,n,n.bit_length(),dict(index.w))
    except OverflowError as e:
        print("unknown",p,mode,repr(e),dict(w))
        return
    def decode(i):
        y=index.select(i)
        assert set(y)==seen and valid(y,R) and index.rank(y)==i
        for bit,pos in reversed(history):
            y[bit]=False
            y[bit]=any(not valid(y,[row]) for row in pos)
        x={v:holds(y,rep[v]) for v in V}
        assert valid(x,G)
        obs=labels(x,D)
        assert all((j in obs)==holds(y,rep[M[2*j][0]]) for j in D)
        return x
    for i in {0,n//2,n-1}:decode(i)
    return n,decode
def target():
    p,j,V,B,T,D,x,r=next(a for a in samples() if a[:2]==((16,0),5))
    R,G,docs=dict(known())[p,j]
    K=dict(records())[p]
    obs={i:tuple(k[2:4]) for i,k in enumerate(K)}
    return V,G,D,obs

if __name__=='__main__':
    V,G,D,obs=target()
    for name,outputs in [('models',{}),('callers',D),('maps',obs)]:
        values=set()
        for mode in ['raw','collapse']:
            result=count(name,V,G,outputs,mode)
            if result:values.add(result[0])
        assert len(values)<=1

