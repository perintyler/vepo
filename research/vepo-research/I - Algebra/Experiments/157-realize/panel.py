from guards import *
from git_replay import TIP,snapshot
from realize import realize
tree={b'tree/'+p:v for p,v in snapshot(TIP).items()}
ins=tuple((p,Guard.PRESENT) for p in sorted(tree))
for shift in (0,1):
    out=tuple((p,Original(ins[i-shift][0])) for i,(p,_) in enumerate(ins))
    expected={p:tree[v.path] for p,v in out}
    original=Plan((b'tree',),ins,out)
    assert apply(original,tree)==expected and realize(original) is None
    z=Plan((b'tree',b'vacant'),ins,out)
    w=realize(z)
    state=tree
    for a in w:state=apply(a,state)
    assert state==expected
    bad=tree|{b'vacant/x':Leaf(1,b'extra')}
    assert apply(original,bad) is not None and apply(z,bad) is None
    print(TIP,shift,len(ins),len(w),len(z.updates()))
