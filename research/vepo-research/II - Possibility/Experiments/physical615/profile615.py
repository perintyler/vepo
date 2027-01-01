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
    def make(k,l,h):
        if l==h:return l
        a=l[1] if l[0] else h[1]
        key=k,shift(l,-a),shift(h,-a)
        if key not in index:
            if len(nodes)>=150000:raise OverflowError('nodes')
            w.charge('nodes',1)
            index[key]=len(nodes)
            nodes.append(key)
        return index[key],a
    def store(edge):
        if edge==NO:raise ValueError('unsat')
        buckets[nodes[edge[0]][0]].append(edge)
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
                    index[key]=u
            w.charge('compact',len(nodes))
            del nodes[len(T):]
            for b in buckets:buckets[b]=list(map(remap,buckets[b]))
            archive={r:remap(e) for r,e in archive.items()}
            w['retained']=len(nodes)
        w['step']=i
        x=YES
        def shape(u):
            T=set()
            S=set()
            def visit(j):
                if j<2 or j in T:return
                T.add(j)
                k,l,h=nodes[j]
                S.add(k)
                visit(l[0])
                visit(h[0])
            visit(u[0])
            return len(T),len(S)
        if i>=1630:
            print("pivot",i,order[i-1],sum(len(B) for B in buckets.values()),len(nodes),[shape(e) for e in buckets[i]])
        for u in buckets.pop(i):
            x=combine(x,u,False)
            if i>=1637:print('joint',shape(x),len(nodes))
            if w['active']>150000:
                rec.cache_clear()
                w['active']=0
        archive[i]=x
        k,l,h=nodes[x[0]]
        store(shift(combine(l,h,True),x[1]) if k==i else x)
    rec.cache_clear()
    assert all(t==1 for t,a in buckets[len(order)+1])
    best=sum(a for t,a in buckets[len(order)+1])
    x={}
    def evaluate(edge):
        t,a=edge
        while t>=2:
            w.charge('walk',1)
            k,l,h=nodes[t]
            t,c=h if x[order[k-1]] else l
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

def instance():
    V,C,H,L,N=inputs()
    path=Path(__file__).parent.parent/'compose584/main.log'
    K,n=json.loads(path.read_text().splitlines()[0][6:])[:2]
    return V,C,H,L,N,K,n

def solve(data,rewards,on=(),off=(),price=True):
    V,C,H,L,N,K,n=data
    rows=C+[(t,) for j in sorted(on) for t in H[j]]+[tuple(-t for t in H[j]) for j in sorted(off)]
    W=[n*rewards.get(i,0)+(b*(2*v-n) if price else 0) for i,(_,_,r,g,b,v) in enumerate(K)]
    base=sum(b*v for _,_,r,g,b,v in K) if price else 0
    w=Work()
    try:
        score,x=maximize(V,rows,[tuple(t[2:4]) for t in K],W,w)
        def sign(t):return (abs(t)==TRUE or x[abs(t)])==(t>0)
        active={i for i,(_,_,r,g,b,v) in enumerate(K) if sign(r) and sign(g)}
        raw=sum(b*(n-v if i in active else v) for i,(_,_,_,_,b,v) in enumerate(K))
        assert (raw if price else 0)-n*sum(rewards.get(j,0) for j in active)==base-score
        assert set(on)<=active and active.isdisjoint(off)
        print('solution',len(active&set(H)),len(active&L),len(active&N),raw/n,(base-score)/n)
        return base-score,raw,x
    finally:print('work',dict(w))
if __name__=='__main__':solve(instance(),{})
