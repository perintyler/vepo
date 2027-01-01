from guards import *
from git_replay import TIP,snapshot
from realize import realize
from routing import minimum
for mode in ('same','shift','across','swap'):
    tree={(b'a/' if mode!='swap' or i%2 else b'b/')+p:v for i,(p,v) in enumerate(sorted(snapshot(TIP).items()))}
    ins=tuple((p,Guard.PRESENT) for p in sorted(tree))
    def dst(i,p):
        if mode=='shift':return ins[i-1][0]
        if mode in ('across','swap'):return (b'a' if p[:1]==b'b' else b'b')+p[1:]
        return p
    out=tuple(sorted((dst(i,p),Original(p)) for i,(p,_) in enumerate(ins)))
    z=Plan((b'a',b'b'),ins,out)
    base=realize(z)
    best=minimum(z)
    state=tree
    for a in best.atoms:state=apply(a,state)
    assert state==apply(z,tree)=={p:tree[v.path] for p,v in out}
    print(TIP,mode,len(ins),len(base),len(best.atoms),best.orders,best.searches,len(z.updates()),flush=True)
