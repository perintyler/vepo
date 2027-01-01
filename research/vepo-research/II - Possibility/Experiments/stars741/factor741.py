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

for key,args in cases():
    if key not in [((80,64),5),((80,64),7),((24,16),5)]:continue
    x,B,F,D,K=args
    ix=Nearest(*args)
    d,u,v=ix.select(0,Work())
    p={i for i in x if u[i]!=v[i]}
    for i in ([667,666,665,80,668,425] if key[0]==(80,64) else [146]):
        incident={j for j,(_,q,n) in enumerate(K) if i in scope(q)}
        paths=Counter(K[j][0] for j in incident)
        print("switch",key,i,"paid" if i in p else "available",x[i],sorted(paths.items())[:4],len(paths))
        if i in p:continue
        memory()
        rows,flags=formula(args,p,ix.active,ix.active^d,i,incident)
        z=Project(rows,flags)
        count=z.n-int(z.accepts(set()))
        try:
            factors=derive(rows,flags)
            assert (0 if factors is None else factors[0])==count
            print("factors",count,factors)
        except OverflowError as e:print('unknown',count,str(e))

