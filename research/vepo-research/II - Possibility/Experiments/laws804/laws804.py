from collections import Counter, defaultdict
from factored_query import choose, bounded
from marginals803 import move, meet, join
from effect_spectrum import Budget
from math import gcd, comb

def trace(q,weights,w):
    z=q.index
    size=z.size
    assert len(weights)==size
    bounded(sum(map(abs,weights)))
    const=sum(weights[j] for j in z.on)
    slope=Counter()
    for j,s in z.signs.items():
        if s<0:const+=weights[j]
        slope[abs(s)]+=weights[j] if s>0 else -weights[j]
    def price(mask):
        w.charge('pricescan',mask.bit_count())
        v=0
        while mask:
            b=mask&-mask;mask-=b
            v+=slope[z.names[b.bit_length()-1]]
        return v
    support=[0]
    for p,(op,x,y) in enumerate(z.nodes[1:],1):
        w.charge('supports',1,200000)
        if op=='power':
            m=0
            for a,b in x:
                assert not (a&b or m&(a|b))
                m|=a|b
        else:
            a,b=support[x.proof],support[y.proof]
            assert not (x.bits&a or y.bits&b)
            if op=='mul':assert not (a&b or x.bits or y.bits or x.shift or y.shift)
            m=a|b|x.bits|y.bits
        support.append(m)
    tab={0:{0:(0,1)}}
    for p in sorted(q.needed):
        w.charge('live',1)
        op,x,y=z.nodes[p]
        degrees=q.needed[p]
        w.charge('states',len(degrees),2000000)
        row=tab[p]={}
        if op=='power':
            v=choose(x,y,degrees,price,w)
            tab[p]={j:(a,b) for j,(a,b,_) in v.items()}
        elif op=='add':
            for e in (x,y):
                tail=tab.get(e.proof,{})
                extra=price(e.bits)
                for j in degrees:
                    v=tail.get(j-e.shift)
                    if v:row[j]=meet(row.get(j),move(v,extra))
        else:
            a,b=tab[x.proof],tab[y.proof]
            for j in degrees:
                top=None
                for k,_,_ in z.circuit._blocks(x,y,j,w):
                    top=meet(top,join(a[k],b[j-k]))
                row[j]=top
        assert len(tab[p])==len(degrees)
    root=z.root
    key=q.distance-root.shift
    offset=const+price(root.bits)
    opt=move(tab[root.proof][key],offset)
    pending=defaultdict(set)
    pending[root.proof].add(key)
    choices={}
    for p in sorted(q.needed,reverse=True):
        if p not in pending:continue
        w.charge("live",1)
        op,x,y=z.nodes[p]
        row=tab.pop(p)
        if op=='power':
            items=sorted((price(b)-price(a),a,b) for a,b in x)
            w.charge("sort",len(items)*len(items).bit_length())
        for d in sorted(pending.pop(p)):
            w.charge("reached",1,500000)
            val,n=row[d]
            if op=='power':
                w.charge("group",len(items))
                if y:
                    r=d//y
                    tie=items[r][0] if 0<r<len(items) and items[r-1][0]==items[r][0] else None
                else:
                    r=sum(int(t<0) for t,a,b in items)
                    tie=0
                fixed=0
                pairs=[]
                take=0
                for i,(delta,a,b) in enumerate(items):
                    if delta==tie:
                        pairs.append((a,b))
                        take+=i<r
                    else:fixed|=b if i<r else a
                assert n==(comb(len(pairs),take) if y else 1<<len(pairs))
                choices[p,d]=(True,(fixed,pairs,take if y else None))
                continue
            arcs=[]
            def add(bits,children):
                w.charge('arcs',1,500000)
                arcs.append((bits,children))
                for c,j in children:
                    if c:pending[c].add(j)
            if op=='add':
                for e in (x,y):
                    u=d-e.shift
                    v=tab.get(e.proof,{}).get(u)
                    if v and v[0]+price(e.bits)==val:add(e.bits,((e.proof,u),))
            else:
                left,right=tab[x.proof],tab[y.proof]
                for k,_,_ in z.circuit._blocks(x,y,d,w):
                    if left[k][0]+right[d-k][0]==val:
                        add(0,((x.proof,k),(y.proof,d-k)))
            assert arcs
            choices[p,d]=False,arcs
    return opt,(root.proof,key),root.bits,choices

def moves(z,dag,w):
    opt,top,mask,choices=dag
    done={(0,0):0}
    ds=set()
    def diff(a,b):
        if a!=b:
            w.charge('moves',1,200000)
            ds.add(tuple(sorted((a&~b,b&~a))))
    for key in sorted(choices):
        power,arcs=choices[key]
        if power:
            a,pairs,r=arcs
            for j,(lo,hi) in enumerate(pairs):
                a|=hi if r and j<r else lo
            if r is None:
                for lo,hi in pairs:diff(lo,hi)
            elif 0<r<len(pairs):
                for i,(lo,hi) in enumerate(pairs):
                    l,h=pairs[0 if i>=r else r]
                    diff(lo|h,hi|l)
            done[key]=a
        else:
            for a,kids in arcs:
                for c in kids:a|=done[c]
                diff(a,done.setdefault(key,a))
    active=z.expand(mask|done[top])
    groups=defaultdict(list)
    for i,s in z.signs.items():groups[abs(s)].append((i,1 if s>0 else -1))
    rows=[]
    for a,b in sorted(ds):
        row={}
        for bits,sign in ((a,1),(b,-1)):
            while bits:
                bit=bits&-bits
                for j,dir in groups[z.names[bit.bit_length()-1]]:row[j]=sign*dir
                bits-=bit
        w.charge('translate',len(row))
        rows.append(row)
    return active,rows
def laws(rows,active,w):
    ids=sorted(set().union(*rows))
    if len(ids)>512:raise OverflowError('width')
    basis={}
    def reduce(x,y,p):
        a,b=y[p],x[p]
        w.charge('field',len(x)+len(y))
        z={i:bounded(a*x.get(i,0)-b*y.get(i,0)) for i in x.keys()|y.keys()}
        div=gcd(*z.values())
        return {i:v//div for i,v in z.items() if v}
    for row in rows:
        for p,other in basis.items():
            if p in row:row=reduce(row,other,p)
        if row:
            i=min(row)
            for p,other in basis.items():
                if i in other:basis[p]=reduce(other,row,i)
            basis[i]=row
    eqs=[]
    for i in ids:
        if i not in basis:
            co={i:1}
            for p,row in basis.items():
                if i in row:
                    den=row[p]
                    prev=co[i]
                    co={j:bounded(v*den) for j,v in co.items()}
                    co[p]=bounded(-row[i]*prev)
                    div=gcd(*co.values())
                    co={j:v//div for j,v in co.items()}
            if co[i]<0:co={j:-v for j,v in co.items()}
            b=sum(v for j,v in co.items() if j in active)
            w.charge('audit',len(rows)*len(co))
            assert all(sum(v*r.get(j,0) for j,v in co.items())==0 for r in rows)
            eqs.append((co,b))
    return ids,eqs

def volume(ids,eqs,w):
    target=tuple(v for row,v in eqs)
    columns=Counter(tuple(row.get(i,0) for row,v in eqs) for i in ids)
    free=columns.pop((0,)*len(eqs),0)
    low=[sum(min(0,col[j])*k for col,k in columns.items()) for j in range(len(eqs))]
    high=[sum(max(0,col[j])*k for col,k in columns.items()) for j in range(len(eqs))]
    dp={target:1<<free}
    for col,k in sorted(columns.items(),key=lambda t:(-sum(abs(v) for v in t[0]),-t[1])):
        for j,v in enumerate(col):
            low[j]-=k*min(0,v)
            high[j]-=k*max(0,v)
        nxt={}
        w.charge("live",1)
        w.charge("dot",len(dp)*(k+1)*len(col))
        for r in range(k+1):
            mult=comb(k,r)
            for rem,n in dp.items():
                key=tuple(a-r*b for a,b in zip(rem,col))
                if all(l<=v<=h for l,v,h in zip(low,key,high)):
                    if key not in nxt:
                        if len(nxt)>=250000:raise OverflowError("frontier")
                        w.charge("dp",1,2000000)
                    nxt[key]=bounded(nxt.get(key,0)+n*mult)
        dp=nxt
    return dp[(0,)*len(eqs)]

