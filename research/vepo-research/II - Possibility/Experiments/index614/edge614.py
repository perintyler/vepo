from rank614 import inputs,queries,Work,Path,offset,project,min_fill,defaultdict,Diagram,inverter


from functools import cache
NO=(0,0)
YES=(1,0)
def shift(edge,c):
    return (edge[0],edge[1]+c) if edge[0] else NO

def maximize(Q,D,W,w):
    G={i+offset:set() for i in D}
    for c in Q:
        s=set(map(abs,c))
        for t in s:G.setdefault(t,set()).update(s-{t})
    order,width=min_fill(G,w)
    ranks={t:i+1 for i,t in enumerate(order)}
    buckets=defaultdict(list)
    nodes=[(len(order)+1,NO,NO),(len(order)+1,YES,YES)]
    index={}
    def make(k,l,h):
        if l==h:return l
        a=l[1] if l[0] else h[1]
        key=k,shift(l,-a),shift(h,-a)
        if key not in index:
            w.charge('nodes',1,150000)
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
        r=NO
        for t in sorted(c,key=lambda t:-ranks[abs(t)]):
            r=make(ranks[abs(t)],r,YES) if t>0 else make(ranks[abs(t)],YES,r)
        store(r)
    for j,a in W.items():
        if a:store(make(ranks[offset+j],YES,(1,a)))
    for i in range(1,len(order)+1):
        if i not in buckets:continue
        x=YES
        for u in buckets.pop(i):
            x=combine(x,u,False)
            if w['active']>150000:
                rec.cache_clear()
                w['active']=0
        k,l,h=nodes[x[0]]
        store(shift(combine(l,h,True),x[1]) if k==i else x)
    rec.cache_clear()
    return sum(a for t,a in buckets[len(order)+1])
if __name__=='__main__':
    V,C,D,L,N=inputs()
    scores={t[1]:int(t[2]) if t[2]!='None' else None for t in map(str.split,Path(__file__).with_name('rank.log').read_text().splitlines()) if t and t[0]=='case'}
    Q,A=project(V,C,D,Work(),True,16)
    for name,W,on,off in queries(D,L,N):
        w=Work()
        try:
            q=Q+tuple((offset+t,) for t in on)+tuple((-offset-t,) for t in off)
            score=maximize(q,D,W,w)
        except ValueError as e:
            if str(e)!='unsat':raise
            score=None
        except OverflowError as e:
            print(name,'unknown',str(e),dict(w))
            continue
        print(name,score,dict(w))
        assert score==scores[name]
