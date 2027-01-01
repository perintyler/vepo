from relation import *
from itertools import product,combinations
import random
from valid import step
rng=random.Random(8201)
def eq(classes,ds,a,b):
    return all(any(a[i] in group and b[i] in group for group in part) for i,part in zip([p for p,s in enumerate(ds) if s>1],classes))
def actual(rows,src,dest,coarse=False):
    rev={n:0 for n in rows}
    changes=0
    for n,table in rows.items():
        for p,v in table.items():
            if (src[p]!=dest[p] if coarse else v[src[p]][0]!=v[dest[p]][0]):changes|=n
            for e in bits(v[src[p]][1]):rev[e]|=n
    seen=0
    while changes&~seen:
        blk=(changes&~seen)&-(changes&~seen)
        seen|=blk
        changes|=rev[blk]
    return seen
def controls(data):
    for fan in (1,10000):
        names,rows=extract(data,fan)
        ds=data[1]
        for coarse in (False,True):
            k=len(rows)//10
            classes,intra,inter,_=partition(rows,ds,k,Counter(),coarse)
            var=[i for i,m in enumerate(ds) if m>1]
            if intra>k:
                low,up=reverse(rows,Counter())
                effects=[]
                for p in var:
                    l=u=0
                    for n,t in rows.items():
                        if p in t:l|=low[n];u|=up[n]
                    if u.bit_count()<=k:effects.append((p,l,u))
                def witness():
                    for j in range(2,len(effects)+1):
                        for r in combinations(effects,j):
                            l=u=0
                            for _,x,y in r:l|=x;u|=y
                            if l.bit_count()<=k:continue
                            for cut in range(1,j):
                                a=b=0
                                for _,_,v in r[:cut]:a|=v
                                for _,_,v in r[cut:]:b|=v
                                if max(a.bit_count(),b.bit_count())<=k:
                                    return ([data[0][p] for p,_,_ in r],cut,a.bit_count(),b.bit_count(),l.bit_count())
                print('counter',witness())
                continue
            for t in range(40):
                x=[rng.randrange(d.bit_count()) for d in ds]
                y=[rng.randrange(d.bit_count()) for d in ds]
                if t%2:
                    for i,part in zip(var,classes):
                        y[i]=rng.choice(next(g for g in part if x[i] in g))
                m=actual(rows,x,y,coarse)
                assert m==actual(rows,y,x,coarse)
                assert (m.bit_count()<=intra if eq(classes,ds,x,y) else m.bit_count()>=inter)
                if not coarse:
                    for j in [names.index(b'run_cli'),rng.randrange(len(names))]:
                        q=1<<j
                        assert bool(q&m)==(step(rows,x,q)!=step(rows,y,q))
            print('real',fan,coarse,intra,inter)
def tiny():
    total=yes=0
    for trial in range(200):
        ds=[3]*rng.randint(1,4)
        names=[1<<i for i in range(rng.randint(2,7))]
        rows={}
        for n in names:
            rows[n]={}
            for p in range(len(ds)):
                if rng.random()<.5:
                    opts=[]
                    for j in range(2):
                        e=sum(t for t in names if rng.random()<.15)
                        opts.append(((e,rng.randrange(2)),e))
                    rows[n][p]=opts
        k=rng.randrange(len(names))
        groups,a,b,_=partition(rows,ds,k,Counter())
        if a>k:continue
        yes+=1
        maps=list(product([0,1],repeat=len(ds)))
        traces={x:[step(rows,x,n) for n in names] for x in maps}
        for x,y in product(maps,repeat=2):
            total+=1
            d=sum(s!=t for s,t in zip(traces[x],traces[y]))
            assert d<=a if eq(groups,ds,x,y) else d>=b
    print('tiny',yes,total)
tiny()
controls(load(Path(sys.argv[1])))
