from masks686 import *
from glue686 import pair
from price_pruning import refuted
def region():
    a,S,out=active()
    I=set().union(*(d for c,d in out))
    H=set().union(*(universal(a,I,d,m) for (c,d),[(m,q)] in out.items()))
    assert len(H)==4057
    H.update(signed({i:a.obs[i] for i in [206,1125]},{1125}))
    H.add(tuple(sorted({-t for j in [1888,1880,1882,1883] for t in a.obs[j]})))
    return a,H,out
def clean(r):
    s=set(r)-{-TRUE}
    if TRUE in s or any(-t in s for t in s):return (TRUE,)
    return tuple(sorted(s))
def rules(a,H,pins):
    f=pins|{TRUE}
    def rewrite(q):
        if f.intersection(q):return (TRUE,)
        return tuple(i for i in q if -i not in f)
    R={clean(rewrite(q)) for q in H}
    for j,r in a.obs.items():
        for t in r:
            if -t in f:R.add(clean(-i for i in r))
            if t in f:R.add(clean(rewrite(tuple(-i for i in r))+(t,)))
    return R-{(TRUE,)}
def prove(a,H,C,f,w):
    R=rules(a,H,f)
    fixed,res=simplify_units(sorted(C),w)
    fixed.add(TRUE)
    rows={clean(q) for q in res}
    todo=sorted(r for r in R if not fixed.intersection(r) and clean(t for t in r if -t not in fixed) not in rows)
    hits=refuted(sorted(C),[tuple(-i for i in r) for r in todo],w)
    bad=[r for r,y in zip(todo,hits) if not y]
    print('check',len(f),len(R),len(R-{clean(q) for q in a.B}),len(todo),len(bad),bad[:12],dict(w))
    return bad
if __name__=='__main__':
    a,H,out=region()
    w=Work()
    f,res=simplify_units(sorted(H),w)
    C=pair(a,a.B,H)
    bad=prove(a,H,C,f,w)
