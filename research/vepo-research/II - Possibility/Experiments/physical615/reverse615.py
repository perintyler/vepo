from rank614 import inputs,queries,Work,Path,offset,project,min_fill,defaultdict,Diagram,inverter


from functools import cache
NO=(0,0)
YES=(1,0)
def shift(edge,c):
    return (edge[0],edge[1]+c) if edge[0] else NO

from part613 import TRUE,sha256,json
def maximize(V,Q,D,W,w):
    G={i:set() for i in V}
    for c in Q+list(D):
        s=set(map(abs,c))-{TRUE}
        for t in s:G.setdefault(t,set()).update(s-{t})
    order,width=min_fill(G,w)
    w['width']=max(width)
    ranks={t:i+1 for i,t in enumerate(order)}
    buckets=defaultdict(list)
    nodes=[(len(order)+1,NO,NO),(len(order)+1,YES,YES)]
    index={}
    end=[len(order)+1,len(order)+1]
    def make(k,l,h):
        if l==h:return l
        a=l[1] if l[0] else h[1]
        key=k,shift(l,-a),shift(h,-a)
        if key not in index:
            if len(nodes)>=150000:raise OverflowError('nodes')
            w.charge('nodes',1)
            index[key]=len(nodes)
            nodes.append(key)
            end.append(min(len(order)+1-k,end[l[0]],end[h[0]]))
        return index[key],a
    def store(edge):
        if edge==NO:raise ValueError('unsat')
        buckets[end[edge[0]]].append(edge)
    def combine(a,b,top):
        if a>b:a,b=b,a
        i,x=a
        j,y=b
        if not i:return b if top else NO
        if top and i==j:return b
        if not top and i==1:return shift(b,x)
        return shift(rec(i,j,y-x if top else None),x if top else x+y)
    @cache
    def rec(i,j,diff):
        w.charge('calls',1)
        w['active']+=1
        if w['active']>400000:raise OverflowError("memo")
        top=diff is not None
        k,a,b=nodes[i]
        t,c,d=nodes[j]
        if k>t:a=b=(i,0)
        if t>k:c=d=(j,0)
        if top:c,d=shift(c,diff),shift(d,diff)
        return make(min(k,t),combine(a,c,top),combine(b,d,top))
    ranks={t:len(order)+1-k for t,k in ranks.items()}
    for c in Q:
        if TRUE in c or any(-t in c for t in c):continue
        r=NO
        for t in sorted(set(c)-{-TRUE},key=lambda t:-ranks[abs(t)]):
            r=make(ranks[abs(t)],r,YES) if t>0 else make(ranks[abs(t)],YES,r)
        store(r)
    for c,a in zip(D,W,strict=True):
        if not a or -TRUE in c or any(-t in c for t in c):continue
        r=(1,a)
        for t in sorted(set(c)-{TRUE},key=lambda t:-ranks[abs(t)]):
            r=make(ranks[abs(t)],YES,r) if t>0 else make(ranks[abs(t)],r,YES)
        store(r)
    archive={}
    for i in range(1,len(order)+1):
        if i not in buckets:continue
        if len(nodes)>55000 and len(nodes)>w['retained']+15000:
            rec.cache_clear()
            w['active']=0
            index.clear()
            needed={e[0] for B in buckets.values() for e in B}|{e[0] for e in archive.values()}
            for j in range(len(nodes)-1,1,-1):
                if j in needed:
                    k,l,h=nodes[j]
                    needed.update([l[0],h[0]])
            T={0:0,1:1}
            def remap(e):return T[e[0]],e[1]
            for j in range(2,len(nodes)):
                if j in needed:
                    k,l,h=nodes[j]
                    key=k,remap(l),remap(h)
                    u=len(T)
                    T[j]=u
                    nodes[u]=key
                    end[u]=end[j]
                    index[key]=u
            w.charge('compact',len(nodes))
            del nodes[len(T):]
            del end[len(T):]
            for b in buckets:buckets[b]=list(map(remap,buckets[b]))
            archive={r:remap(e) for r,e in archive.items()}
            w['retained']=len(nodes)
        w['step']=i
        x=YES
        for u in buckets.pop(i):
            x=combine(x,u,False)
            if w['active']>150000:
                rec.cache_clear()
                w['active']=0
        archive[i]=x
        @cache
        def eliminate(t):
            if end[t]!=i:return (t,0)
            k,l,h=nodes[t]
            w.charge('forget',1)
            if len(order)+1-k==i:return combine(l,h,True)
            return make(k,shift(eliminate(l[0]),l[1]),shift(eliminate(h[0]),h[1]))
        store(shift(eliminate(x[0]),x[1]))
        eliminate.cache_clear()
    rec.cache_clear()
    assert all(t==1 for t,a in buckets[len(order)+1])
    best=sum(a for t,a in buckets[len(order)+1])
    x={}
    def evaluate(edge):
        t,a=edge
        while t>=2:
            w.charge('walk',1)
            k,l,h=nodes[t]
            t,c=h if x[order[-k]] else l
            a+=c
        return t,a
    for i in range(len(order),0,-1):
        M=[]
        for bit in [False,True]:
            x[order[i-1]]=bit
            t,a=evaluate(archive.get(i,YES))
            if t:M.append((a,bit))
        assert M
        x[order[i-1]]=max(M)[1]
    def sign(t):return (abs(t)==TRUE or x[abs(t)])==(t>0)
    assert all(any(sign(t) for t in c) for c in Q)
    assert best==sum(a for c,a in zip(D,W) if all(sign(t) for t in c))
    return best,x


