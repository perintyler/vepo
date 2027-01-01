from collections import Counter, defaultdict
from factored_query import choose, bounded
from effect_spectrum import Budget

def meet(a,b):
    if b is None: return a
    if a is None or b[0]<a[0]:return b
    if a[0]<b[0]:return a
    return a[0],bounded(a[1]+b[1])

def join(a,b):
    return a[0]+b[0],bounded(a[1]*b[1])

def move(a,b):
    return None if a is None else (a[0]+b,a[1])

def power(labels,step,out,price,charge,work):
    k=len(labels)
    work.charge('power_setup',k*k.bit_length())
    items=sorted((price(b)-price(a),a,b) for a,b in labels)
    vals=choose(labels,step,range(0,k*step+1,step or 1),price,work)
    if not step:
        v,n=join(out[0],vals[0])
        for delta,a,b in items:
            m=n if delta else n//2
            charge(a,b,(v-min(0,delta),m))
            charge(b,a,(v+max(0,delta),m))
        return
    work.charge('power_scan',3*(k+1))
    def at(r,offset):
        if 0<=r+offset<=k and step*r in out:
            return join(out[step*r],vals[step*(r+offset)])
    prefix=[]
    low=high=None
    for r in range(k+1):
        low=meet(low,at(r,0))
        high=meet(high,at(r,-1))
        prefix.append((low,high))
    suffix=[None]*(k+1)
    low=high=None
    for r in range(k,-1,-1):
        low=meet(low,at(r,1))
        high=meet(high,at(r,0))
        suffix[r]=low,high
    i=0
    while i<k:
        delta=items[i][0]
        j=i+1
        while j<k and items[j][0]==delta:j+=1
        low=meet(prefix[i][0],move(suffix[j][0],-delta))
        high=meet(move(prefix[i][1],delta),suffix[j][1])
        for r in range(i+1,j):
            val=at(r,0)
            if val:
                v,n=val
                low=meet(low,(v,n*(j-r)//(j-i)))
                high=meet(high,(v,n*(r-i)//(j-i)))
        for _,a,b in items[i:j]:
            charge(a,b,low)
            charge(b,a,high)
        i=j

def conditional(q,weights,w):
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
    offers=defaultdict(dict)
    answers={}
    def charge(on,off,val):
        if val is None:return
        assert not on&off
        w.charge('broadcast',on.bit_count()+off.bit_count())
        for mask,sign in ((on,1),(off,-1)):
            while mask:
                bit=mask&-mask
                i=sign*z.names[bit.bit_length()-1]
                answers[i]=meet(answers.get(i),val)
                mask-=bit
    def offer(p,j,val):
        if p:
            w.charge('offers',1)
            costs=offers[p]
            if j not in costs:w.charge('outside',1,2000000)
            costs[j]=meet(costs.get(j),val)
    assert not root.bits&support[root.proof]
    charge(root.bits,((1<<len(z.names))-1) & ~(support[root.proof]|root.bits),opt)
    offer(root.proof,key,(offset,1))
    for p in sorted(q.needed,reverse=True):
        w.charge('live',1)
        out=offers.pop(p)
        assert tab.pop(p).keys()==out.keys()
        op,x,y=z.nodes[p]
        if op=='power':
            power(x,y,out,price,charge,w)
        elif op=='add':
            for e in (x,y):
                tail=tab.get(e.proof,{})
                extra=price(e.bits)
                best=None
                for j,val in out.items():
                    r=j-e.shift
                    if r in tail:
                        down=move(val,extra)
                        offer(e.proof,r,down)
                        best=meet(best,join(tail[r],down))
                charge(e.bits,support[p]&~(e.bits|support[e.proof]),best)
        else:
            a,b=tab[x.proof],tab[y.proof]
            for j,val in out.items():
                for k,_,_ in z.circuit._blocks(x,y,j,w):
                    offer(x.proof,k,join(val,b[j-k]))
                    offer(y.proof,j-k,join(val,a[k]))
    assert not offers
    pairs=[]
    for j in range(size):
        if j in z.signs:
            i=z.signs[j]
            pair=answers.get(-i),answers.get(i)
        else:
            pair=(None,opt) if j in z.on else (opt,None)
        assert meet(*pair)==opt
        assert (pair[0] is None)==(q.frequency[j]==q.total)
        assert (pair[1] is None)==(q.frequency[j]==0)
        pairs.append(pair)
    return opt,pairs
