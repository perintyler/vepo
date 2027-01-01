from free818 import *
from factored_query import choose,best,Optimum
E=Path(__file__).parent

def byprice(z,c,free,distance,weights,w):
    M,order,keep,blocks,m=c
    free=set(free)
    bits={v:1<<j for j,v in enumerate(z.names)}
    multiple=Counter(map(abs,z.signs.values()))
    assert all(multiple[abs(z.signs[j])]==1 for j in free)
    banned=sum(bits[abs(z.signs[j])] for j in free)
    shift=sum(z.signs[j]<0 for j in free)
    assert not z.root.bits&banned
    allowed={};alive={0};powers={}
    for p in order:
        op,x,y=z.nodes[p]
        if op=='power':
            base=fixed=0
            pairs=[]
            for (a,b),masks in zip(x,blocks[p],strict=True):
                l=a in masks and not a&banned
                h=b in masks and not b&banned
                if not l and not h:break
                if l and h:pairs.append((a,b))
                else:fixed|=a if l else b
                base+=int(h and not l)*y
            else:
                powers[p]=base,fixed,pairs,y
                alive.add(p)
        elif op=='add':
            allowed[p]=[e for e in keep[p] if not e.bits&banned and e.proof in alive]
            if allowed[p]:alive.add(p)
        elif x.proof in alive and y.proof in alive:alive.add(p)
    assert z.root.proof in alive
    order,uses=reachable(z,z.root,w,allowed)
    w['adjusted']=len(order)
    offset=sum(weights[i] for i in z.on)
    cost=Counter()
    for j,s in z.signs.items():
        if j not in free:
            if s<0:offset+=weights[j]
            cost[abs(s)]+=weights[j] if s>0 else -weights[j]
    def price(mask):
        w.charge('labels',mask.bit_count())
        v=0
        while mask:
            bit=mask&-mask;mask-=bit
            v+=cost[z.names[bit.bit_length()-1]]
        return v
    done={0:{0:(0,1,0)}}
    for p in order:
        op,x,y=z.nodes[p]
        row=done[p]={}
        def insert(d,v,n,u):
            if d not in row:w.charge('states',1,2000000)
            row[d]=best(row.get(d),v,n,u)
        if op=='power':
            base,fixed,items,step=powers[p]
            off=price(fixed)
            opts=choose(items,step,range(0,len(items)*step+1,step or 1),price,w)
            for d,(v,n,u) in opts.items():insert(base+d,v+off,n,u|fixed)
            continue
        if op=='add':
            for e in allowed[p]:
                off=price(e.bits)
                w.charge("extend",len(done[e.proof]))
                for d,(v,n,u) in done[e.proof].items():insert(d+e.shift,v+off,n,u|e.bits)
        else:
            a,b=done[x.proof],done[y.proof]
            w.charge("pairs",len(a)*len(b))
            for i,(v,n,u) in a.items():
                for j,(r,m,t) in b.items():
                    old=row.get(i+j)
                    if old is None or v+r<=old[0]:insert(i+j,v+r,n*m,u|t)
        for e in (allowed[p] if op=='add' else (x,y)):
            uses[e.proof]-=1
            if not uses[e.proof]:del done[e.proof]
    def unit(b):return weights[b.bit_length()-1] if b else 0
    opts=choose([(0,1<<i) for i in sorted(free)],1,range(len(free)+1),unit,w)
    winner=None
    for i,(v,n,u) in done[z.root.proof].items():
        j=distance-i-z.root.shift+shift
        if j in opts:
            w.charge("join",1)
            r,m,t=opts[j]
            winner=best(winner,v+r,n*m,(u,t))
    if winner is None:return None
    value,n,(u,t)=winner
    chosen=(FactoredSpectrum.expand(z,u|z.root.bits)-free)|frozenset(i for i in free if t>>i&1)
    assert len(chosen)==distance-M
    assert sum(weights[i] for i in chosen)==value+offset+price(z.root.bits)
    return Optimum(value+offset+price(z.root.bits),n,chosen)

