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
    from collections import Counter
    stop=len(order)-max(width)
    cnt=Counter(abs(t) for c in Q+list(D) for t in c)
    order[stop-1:]=sorted(order[stop-1:],key=lambda t:(-cnt[t],t))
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
    from heapq import heappush,heappop
    def tail(start):
        supports=[0,0]
        for j,l,h in nodes[2:]:supports.append((1<<(j-start) if j>=start else 0)|supports[l[0]]|supports[h[0]])
        items=sorted((e for B in buckets.values() for e in B),key=lambda e:-supports[e[0]].bit_count())
        packets=[]
        buckets.clear()
        for e in items:
            u=supports[e[0]]
            w.charge("packet",len(packets))
            choices=[((s&u).bit_count(),-(s|u).bit_count(),-j) for j,(s,f) in enumerate(packets) if (s|u).bit_count()<=8]
            if not choices or not u:packets.append((u,e))
            else:
                j=-max(choices)[-1]
                s,f=packets[j]
                packets[j]=s|u,combine(f,e,False)
        for _,e in packets:store(e)
        w['remaining']=sum(e[0]>1 for _,e in packets)
        potentials=[None,0]
        for k,l,h in nodes[2:]:
            potentials.append(max(potentials[t]+a for t,a in [l,h] if t))
        upper=sum(a+potentials[t] for B in buckets.values() for t,a in B)
        roots=tuple(sorted(t for B in buckets.values() for t,a in B if t>1))
        def branch(e):
            t,b=e
            return potentials[t]+b
        queue=[]
        dist={}
        def push(state,cost,bits):
            if state in dist and dist[state]<=cost:return
            w.charge('push',1,200000)
            w.charge('cells',len(state),2000000)
            dist[state]=cost
            heappush(queue,(cost,-(nodes[state[0]][0] if state else len(order)+1),state,bits))
        push(tuple(sorted(roots,key=lambda t:(nodes[t][0],t))),0,0)
        while queue:
            cost,negk,state,bits=heappop(queue)
            if dist[state]!=cost:continue
            if not state:
                return upper-cost,{order[j-1]:bool(bits>>(j-start)&1) for j in range(start,len(order)+1)}
            w.charge('expanded',1)
            k=-negk
            for value in [0,1]:
                i=0
                nxt=[]
                regret=0
                while i<len(state) and nodes[state[i]][0]==k:
                    t=state[i]
                    e=nodes[t][value+1]
                    if not e[0]:break
                    regret+=potentials[t]-branch(e)
                    if e[0]!=1:nxt.append(e[0])
                    i+=1
                else:
                    assert regret>=0
                    w.charge('moves',len(state))
                    nxt.extend(state[i:])
                    push(tuple(sorted(nxt,key=lambda t:(nodes[t][0],t))),cost+regret,bits|(value<<(k-start)))
        raise ValueError('unsat')
    stop=len(order)-max(width)
    for i in range(1,stop):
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
        for u in buckets.pop(i):
            x=combine(x,u,False)
            if w['active']>150000:
                rec.cache_clear()
                w['active']=0
        archive[i]=x
        k,l,h=nodes[x[0]]
        store(shift(combine(l,h,True),x[1]) if k==i else x)
    rec.cache_clear()
    best,x=tail(stop)
    def evaluate(edge):
        t,a=edge
        while t>=2:
            w.charge('walk',1)
            k,l,h=nodes[t]
            t,c=h if x[order[k-1]] else l
            a+=c
        return t,a
    for i in range(stop-1,0,-1):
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
