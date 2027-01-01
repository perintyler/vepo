from scope719 import *
from random import Random
from image_front import signed
from pathlib import Path
def check(ix,yes,no):
    z=ix.z
    u,s,v,w=1,0,0,1
    for root in ix.constrain(yes,no,False):
        if not root[0]:return None
        # edge offsets are normalized, so minimum fee at a node is zero.
        g={0:(0,0),1:(0,1)}
        for n in sorted(z.reachable(root)):
            i,l,h=z.nodes[n]
            g[n]=(sum(g[k][0]+z.sizes[k]*f for k,f in [l,h]),sum(g[k][1] for k,f in [l,h] if f==0))
        k,f=root
        t=z.sizes[k]
        a,b=g[k]
        u,s,v,w=u*t,s*t+(a+t*f)*u,v+f,w*b
    return u,s,v,w
def trial(key,args,policy,previous,cls=Circuit):
    x,B,F,D,K=args
    a=cls(args,policy)
    a.compile()
    old=None
    if previous:
        old=Full(args)
        old.compile()
        old.domains()
    rng=Random(719)
    ids=[i for i in range(len(K)) if a.dom[a.root]>>i&1]
    stats=Counter()
    for j in range(13):
        pick=rng.sample(ids,6)
        yes=set(pick[:j%4])
        no=set(pick[4:]) if j else set()
        t=a.query(yes,no)
        if old:
            assert t==check(old,yes,no)
            stats["all"]+=1
        pin={i:K[i][1] for i in yes|no}
        direct=EffectFamily(x,B,set(F)|signed(pin,labels(x,pin)^yes),D,K)
        assert (t is not None)==bool(direct.count)
        if t:
            assert direct.root[1]==t[2]
            stats["feasible"]+=1
        stats["direct"]+=1
        stats["scan"]+=direct.work["scan"]
    print("checked",key,dict(stats),dict(a.w))
if __name__=='__main__':
    folder=Path(__file__).parent
    prior=(folder.parent/'intent718/scope.log').read_text()
    current=(folder/'scope.log').read_text()
    for key,args in cases():
        for policy in (1,0):
            if "ok "+str(policy)+" "+str(key)+" " in current:
                trial(key,args,policy,"full "+str(key)+" " in prior)
                break
