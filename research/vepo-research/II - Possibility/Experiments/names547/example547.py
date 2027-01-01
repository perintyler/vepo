from all547 import *
from median_format import check
a,F,C,T,W,base=instance()
image,x,I,fixed,lost=solve(a,C,T,W)
for c,r in rules():
    if r[2]!='LeaseMeta':continue
    v,n,z=search(1,x,C+[(-i,) for i in c],Work())
    assert v==1 and n==1
    for j,t in enumerate(T):
        if all(satisfies(c,z|{TRUE:True}) for c in t)!=(j not in lost):print('preference changes',j)
    print('bits',[(i,z[i],i in fixed) for i in x if z[i]!=x[i]])
    y=lift(a.atlas,{i:z[i] for i in a.source},a.archive)
    image=observe(a.atlas.paths,a.atlas.materialize(y),Work())
    print('checks',check(variants(a),'crates/vepo-project/src/reconcile.rs',image))
    for m in re.finditer(rb'(?m)^.*struct LeaseMeta.*$',image[r[0]]):
        print('head',image[r[0]][m.start()-150:m.end()])
    print('ordinal',a.rank(image))
    break
