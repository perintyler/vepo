from support import *
sys.path.extend(str(base/k) for k in ['volume55','certcost57'])
from dp import optimize,verify,valid
dom,rawboxes,costs,order=json.loads((base/'minimax59/public.json').read_bytes())
boxes=tuple(tuple(map(tuple,b)) for b in rawboxes)
def full(P,D,Q):
    paid={p:0 for p in dom}
    d=dom.copy()
    for i,(p,b) in enumerate(index):
        if D>>i&1: d[p]^=b
        elif not P>>i&1: paid[p]|=b
    w=Counter()
    f=optimize(d,boxes,costs,paid,w,20,Q-P.bit_count())
    verify(f,paid,costs,boxes)
    assert f[0][0]==12243
    hit=[(k,-v,c,s) for c,k,v,s in f if c<=12263 and v>=V]
    if not hit: return None
    q,v,c,s=min(hit)
    x=sum(1<<i for i,(p,b) in enumerate(index) if s[p]&b)
    assert (x|P).bit_count()==P.bit_count()+q and not D&x
    return x,s
L,G,H,T=[sum(ids[p,k] for c,k in ops if c==1) for p,n,ops in raw if n==1 and 2<=sum(c==1 for c,k in ops)<=5 and 'warm_target' not in p]
if __name__=='__main__':
    D=G&-G|H&-H
    for P in [0,L|H&~D,L|H&~D|G&~D]:
        x,s=full(P,D,90)
        w=Counter()
        t=completion(P,D,90,w)
        print('positive',P.bit_count(),(x|P).bit_count(),score(x),'restricted',None if t is None else (t|P).bit_count())
        z=B.copy()
        for b in bits(x):
            p,k=index[b.bit_length()-1]
            z[p]|=k
        print('difference',[(p,s[p],z[p],B[p],costs[p]) for p in z if z[p]!=s[p]])
