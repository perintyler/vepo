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
    def rank(observed):
        assert D and observed<=D.keys()
        y={}
        for j in D:
            t=rep[M[2*j][0]]
            b=(j in observed)==(t>0)
            if abs(t)==TRUE:assert b
            else:assert y.setdefault(abs(t),b)==b
        assert y.keys()==seen
        i=index.rank(y)
        assert labels(decode(i),D)==observed
        return i
    return n,decode,rank
def target():
    p,j,V,B,T,D,x,r=next(a for a in samples() if a[:2]==((16,0),5))
    R,G,docs=dict(known())[p,j]
    K=dict(records())[p]
    obs={i:tuple(k[2:4]) for i,k in enumerate(K)}
    return V,G,D,obs

from contextlib import redirect_stdout
from io import StringIO
from independent672 import verify

def small():
    seed=Random(672)
    checks=witnesses=0
    for _ in range(300):
        V=set(range(1,seed.randint(2,7)))
        F={tuple(i*seed.choice([-1,1]) for i in seed.sample(sorted(V),seed.randint(1,min(3,len(V))))) for k in range(seed.randrange(9))}
        D={j:tuple(i*seed.choice([-1,1]) for i in seed.sample(sorted(V),seed.randint(0,min(2,len(V))))) for j in range(seed.randint(1,7))}
        expected={frozenset(labels(x,D)) for b in product([False,True],repeat=len(V)) if valid(x:=dict(zip(sorted(V),b)),F)}
        if not expected:continue
        assert verify(V,F,D,Meter())[0]==len(expected)
        for m in ['raw','collapse']:
            with redirect_stdout(StringIO()):n,decode,rank=count("small",V,F,D,m)
            assert n==len(expected)
            assert {rank(y) for y in expected}==set(range(n))
        checks+=1
        witnesses+=len(expected)
    print("small",checks,witnesses)

def test():
    rng=Random(672000)
    V,G,D,obs=target()
    p,j,_,B,T,_,a,r=next(i for i in samples() if i[:2]==((16,0),5))
    R,g,docs=dict(known())[p,j]
    assert G==g
    K=[(path,(i,k),n) for path,t,i,k,n in dict(records())[p]]
    ans=plans(a,B|T,D,K)
    masks=[m for cost in sorted(ans) for m in sorted(ans[cost],key=sorted)]
    affected={j for j,row in obs.items() if R&set(map(abs,row))}
    old=labels(a,obs)&affected
    signatures={frozenset(labels(toggle(a,z),obs)&affected):i for i,z in enumerate(masks)}
    assert len(signatures)==len(masks)==6
    assert all(m<=R for m in masks)
    print("signatures",len(affected),[len(t^old) for t in signatures])
    for name,d in [('callers',D),('maps',obs)]:
        N,select,rank=count(name,V,G,d,"collapse")
        def encode_output(y):
            j=signatures[frozenset(y&affected)]
            return rank((y-affected)|old)*6+j
        def output(k):
            i,j=divmod(k,6)
            return toggle(select(i),masks[j])
        indices=[0,N//2,N-1]+[rng.randrange(N) for _ in range(12)]
        values=set()
        for i in indices:
            x=select(i)
            assert rank(labels(x,d))==i
            assert plans(x,B|T,D,K)==ans
            for j,z in enumerate(masks):
                y=toggle(x,z)
                assert valid(y,B|T) and labels(x,D)==labels(y,D)
                t=frozenset(labels(y,obs))
                values.add(t)
                if name=="maps":
                    assert encode_output(t)==6*i+j
                    assert output(6*i+j)==y
        assert len(values)==90
        print('audited',name,len(indices),len(values),6*N)
    try:encode_output(set())
    except (AssertionError,KeyError):print('invalid rejected')
    else:raise AssertionError
if __name__=="__main__":
    small()
    test()
