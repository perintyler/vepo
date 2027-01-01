from alias690 import *
from sample666 import model
def trim(a,H,w):
    C=pair(a,a.B,H)
    f,res=simplify_units(sorted(H),w)
    pins=sorted(f)
    fixed=refuted(sorted(C),[(-i,) for i in pins],w)
    least={i for i,known in zip(pins,fixed) if not known}
    assert not prove(a,H,C,least,w)
    print('overwrite',len(least),sorted(least))
    B={clean(q) for q in a.B}
    R=rules(a,H,least)-B
    keep=[]
    rows=sorted(R,key=lambda r:(len(r),r),reverse=True)
    for j in range(0,len(rows),64):
        batch=rows[j:j+64]
        hits=refuted(sorted(B)+keep+rows[j+64:],[tuple(-i for i in r) for r in batch],w)
        keep.extend(r for r,h in zip(batch,hits) if not h)
    keep=set(keep)
    todo=sorted(R-keep)
    assert all(refuted(sorted(B|keep),[tuple(-i for i in r) for r in todo],w))
    print('guard',len(H),len(B),len(R),len(keep),sum(map(len,keep)),dict(w))
    return least,keep
def witness(a,least,H,w):
    G=sorted(a.B|signed(a.obs,a.input))
    missing=set(least)
    examples=[]
    for i in sorted(least):
        if i not in missing:continue
        x=model(set(a.x),G,(i,),[{abs(t) for t in least if t<0}],w)
        if not x:continue
        assert valid(x,G)
        y=x|{abs(t):t>0 for t in least}
        assert valid(y,H) and labels(y,a.obs)==a.input
        examples.append(sorted(k for k in a.x if x[k]!=a.x[k]))
        missing={t for t in missing if holds(x,t)}
    print('witness',len(examples),sorted(missing),dict(w))
    print('examples',examples)
    return missing
if __name__=='__main__':
    a,H,out=region()
    least,keep=trim(a,H,Work())
    witness(a,least,H,Work())
