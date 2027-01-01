from full741 import *
from lift_constraints import components
from math import prod

def derive(rows,flags):
    w=Work()
    w.charge("encode",sum(1+len(c) for c in rows),2000000)
    state=simplify_units(rows,w)
    if not state:return None
    fixed,rows=state
    visible=flags-set(map(abs,fixed))
    rows={frozenset(c) for c in rows}
    while True:
        pos=defaultdict(list)
        for c in rows:
            w.charge("scan",len(c))
            for t in c:
                if abs(t) not in flags:pos[t].append(c)
        if not pos:break
        def price(i):return len(pos.get(i,[]))*len(pos.get(-i,[])),abs(i)
        i=abs(min(pos,key=price))
        a,b=pos[i],pos[-i]
        rows.difference_update(a,b)
        for c in a:
            for d in b:
                w.charge("res",len(c)+len(d),200000)
                e=(c|d)-{i,-i}
                if not any(-v in e for v in e):rows.add(e)
    assert all(rows)
    free=visible-{abs(t) for c in rows for t in c}
    sizes=[]
    for part in components(rows,w):
        vs=sorted({abs(t) for c in part for t in c})
        if len(vs)>14:raise OverflowError("width")
        w.charge("grid",2**len(vs),2000000)
        w.charge("eval",2**len(vs)*sum(map(len,part)))
        sizes.append((len(vs),sum(valid(dict(zip(vs,v)),part) for v in product((0,1),repeat=len(vs)))))
    cardinality=(1<<len(free))*prod(n for _,n in sizes)
    empty=not fixed&flags and all(min(c)<0 for c in rows)
    return cardinality-int(empty),int(empty),sorted(i-TRUE-1 for i in fixed&flags),sorted(i-TRUE-1 for i in free),sorted(sizes),sorted(sorted((abs(t)-TRUE-1)*(1 if t>0 else -1) for t in c) for c in rows),dict(w)


from conditional742 import setup
from nearest_budget import encode
args,ix,d,p,star=setup()
x,B,F,D,K=args
assert {( -129,668),(-129,126)}<=F and (-126,668) in B
assert all(ix.obs[j]==(TRUE,i) for j,i in [(606,668),(148,126),(152,129)])
assert not x[126] and x[129] and not x[668]
print("markers",[(j,K[j]) for j in [606,148,152]])
near=ix.active^d

def certify(flip):
    w=Work()
    total=F|{(668,),(flip,)}
    ph,rows,flags,pays,top=encode(x,B,total,D,ix.obs,w)
    fixed,_=simplify_units(ph,w)
    mask={i-2*max(x) for i in fixed&pays}
    assert len(mask)==60 and mask==((p|{668}) if flip<0 else (p-{129})|{668,126})
    rows=set()
    def add(row):
        c=frozenset(row)-{-TRUE}
        if TRUE not in c and not any(-i in c for i in c):rows.add(c)
    def pin(a,on):
        if on:
            for t in a:add([t])
        else:add([-t for t in a])
    for row in B:add(row)
    for row in total:add(toggled(row,mask))
    for a in D.values():pin(toggled(a,mask),all(holds(x,t) for t in a))
    for j,a in ix.obs.items():
        pin(a,j in ix.active)
        b=toggled(a,mask)
        f=TRUE+1+j
        t=-f if j in near else f
        for lit in b:add([-t,lit])
        add([t]+[-lit for lit in b])
    result=derive(rows,flags)
    count,emp,on,free,parts,clauses,work=result
    assert count==1152 and not emp
    assert on==([606,647] if flip<0 else [148,152,606,647])
    assert clauses==[[-654,641],[-652,650]] and parts==[(2,3),(2,3)]
    print("forced",flip,len(mask),sorted(mask-p),sorted(p-mask),dict(w),result)
    return free,parts,clauses
assert certify(129)==certify(-129)
print("partition",458900+2*1152)
