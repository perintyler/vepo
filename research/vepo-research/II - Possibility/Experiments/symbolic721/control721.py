from sym721 import *
from pathlib import Path
from random import Random
from image_front import signed

if __name__=="__main__":
    previous=(Path(__file__).parent.parent/'intent718/scope.log').read_text()
    for key,args in cases():
        if "full "+str(key)+" " not in previous:continue
        x,B,F,D,K=args
        a=Form(args)
        seq=order(a)[0]
        ix=Full(args)
        ix.compile()
        ix.domains()
        rng=Random(721)
        stats=Counter()
        for j in range(6):
            choose=rng.sample(sorted(ix.all),4)
            y=set(choose[:j%3])
            n=set(choose[2:]) if j else set()
            t=check(ix,y,n)
            pins={i:K[i][1] for i in y|n}
            direct=EffectFamily(x,B,set(F)|signed(pins,labels(x,pins)^y),D,K)
            assert bool(t)==bool(direct.count)
            if t:assert t[2]==direct.root[1]
            stats['direct']+=1
            for mode in [False,True]:
                z=ADD(seq,mode)
                try:r=z.solve(a,seq,y,n)
                except OverflowError:
                    stats["unknown"]+=1
                    continue
                assert r==t
                stats["ok"]+=1
                stats["nodes"]+=z.w['nodes']
        print(key,dict(stats))
