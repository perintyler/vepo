from query711 import *
from verify708 import Map,Solver
from inspect709 import get
from pathlib import Path
import json

def data(name):
    rows=(Path(__file__).parent.parent/'packing710'/(name+'.log')).read_text().splitlines()
    selected=set(json.loads(next(l[5:] for l in rows if l.startswith('cert ')))[0])
    y,B,F,D,K=get()[:5]
    assert selected<=y.keys()
    return {i:i in selected for i in y},B,F,D,K

def case(args):
    x,B,F,D,K=args
    ix=Solver(*args)
    z=Map(range(len(K)))
    root=z.compile(ix.root)
    print("family",z.sizes[root[0]],dict(ix.work),dict(z.w))
    for unit in (False,True):
        priced=[(p,t,1 if unit else n) for p,t,n in K]
        for waived in (False,True):
            paid={p for p,t,n in K} if waived else set()
            ix=Query(z,root,priced,paid)
            counts=ix.counts
            print("front",unit,waived,sorted(counts.items()),dict(ix.w))
            for c,n in sorted(counts.items()):
                for j in sorted({0,n//2,n-1}):
                    d=ix.select(c,j)
                    assert ix.rank(c,d)==j
                    assert c==(len({K[i][0] for i in d}-paid),sum(priced[i][2] for i in d),c[2])
                    actual,u,y,w=witness(x,B,F,D,K,d,c)
                    print('witness',c,j,actual,len(d),sum(x[i]!=u[i] for i in x),w['states'],w['scan'])
            if not waived:
                try:
                    direct=ImageFront(x,B,F,D,priced)
                    print("numeric",unit,len(direct.plans),sum(t.count for t in direct.plans.values()),dict(direct.work))
                    assert direct.plans.keys()==counts.keys()
                    if sum(t.count for t in direct.plans.values())<=512:
                        assert sum(counts.values())<=512
                        assert direct.effects().keys()=={(c,ix.select(c,j)) for c,n in counts.items() for j in range(n)}
                        print("all identities agree")
                except OverflowError as e:print('control unknown',str(e))
if __name__=='__main__':
    for name in ['double','greedy']:
        print(name)
        case(data(name))
