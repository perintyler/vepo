from probe722 import *
from image_front import signed
from pathlib import Path
from random import Random
import ast
if __name__=='__main__':
    f=Path(__file__).parent
    orig=(f.parent/'symbolic721/scope.log').read_text()
    prev=(f.parent/'decision719/scope.log').read_text()
    now=(f/'scope.log').read_text()
    for key,args in cases():
        if not "ok "+str(key)+" " in now:continue
        x,B,F,D,K=args
        a=Reform(args)
        seq=order(a)[0]
        stats=Counter()
        rng=Random(722)
        for j in range(8):
            ids=rng.sample(sorted(a.channels),6)
            y=set(ids[:j%4])
            n=set(ids[3:]) if j else set()
            obs={i:K[i][1] for i in y|n}
            direct=EffectFamily(x,B,set(F)|signed(obs,labels(x,obs)^y),D,K)
            try:t=ADD(seq).solve(a,seq,y,n)
            except OverflowError:
                stats['unknown']+=1
                continue
            assert bool(t)==bool(direct.count)
            if t:assert direct.root[1]==t[2]
            stats["ok"]+=1
            stats["feasible"]+=int(bool(t))
            if not j:
                for line in orig.splitlines():
                    prefix="match 0 "+str(key)+" "
                    if line.startswith(prefix):
                        assert ast.literal_eval(line[len(prefix):].split(" {")[0])==t
                        stats['previous']+=1
                for line in prev.splitlines():
                    prefix="ok 1 "+str(key)+" "
                    if line.startswith(prefix):
                        assert tuple(map(int,line[len(prefix):].split(" {")[0].split()[1:]))==t
                        stats["circuit"]+=1
        print(key,dict(stats))
