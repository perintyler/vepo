from inspect718 import *
from pathlib import Path
from image_front import signed
from random import Random
def same(z,a,v,b):
    todo=[(a,b)]
    seen=set()
    while todo:
        l,r=todo.pop()
        if (l,r) in seen:continue
        seen.add((l,r))
        assert l[1]==r[1]
        if min(l[0],r[0])<2:
            assert l[0]==r[0]
        else:
            i,l0,l1=z.nodes[l[0]]
            j,r0,r1=v.nodes[r[0]]
            assert i==j
            todo.extend([(l0,r0),(l1,r1)])
def run(key,args):
    x,B,F,D,K=args
    rng=Random(718)
    ix=Full(args)
    ix.compile()
    ix.domains()
    z=ix.z
    t=Counter()
    ids=sorted(ix.all)
    baseline=EffectFamily(*args)
    used={baseline.diagram.nodes[n][0] for n in baseline.diagram.reachable(baseline.root)}
    for k in range(17):
        yes=set() if not k else set(rng.sample(ids,1+(k-1)%3))
        no=set(rng.sample(ids,2)) if k>5 else set()
        pins={i:K[i][1] for i in yes|no}
        a=ix.globalize(ix.constrain(yes,no))
        if yes&no:
            assert a==EMPTY
            continue
        direct=EffectFamily(x,B,set(F)|signed(pins,labels(x,pins)^yes),D,K)
        same(z,a,direct.diagram,direct.root)
        t["queries"]+=1
        t["feasible"]+=int(bool(a[0]))
        t["missed"]+=int(bool(a[0] and yes-used))
        t["scans"]+=direct.work['scan']
    print("match",key,len(str(ix.total)),dict(t),dict(ix.w),dict(z.work))
if __name__=='__main__':
    ids=(Path(__file__).parent/'scope.log').read_text()
    ks=groups()
    for p,j,V,B,T,D,x,r in samples():
        key=(p,j)
        if "full "+str(key)+" " in ids:
            try:run(key,(x,B,B|T,D,ks[p]))
            except OverflowError as e:print("unknown",key,str(e))
