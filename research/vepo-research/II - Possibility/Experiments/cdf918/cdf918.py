from pivot917 import *
E=Path(__file__).parent
def solve(c,cap,conditions,w):
    pool=Circuit(w)
    roots={None:None}
    def build(no):
        A={0:(0,0)}
        for p in c.live:
            w.charge('scan',1)
            op,x,y,fee=c.proofs[p]
            a=A[x.proof]
            if op=='lit':
                A[p]=a if y not in no else None
                continue
            b=A[y.proof]
            if op=='mul':
                if a is None or b is None:
                    A[p]=None
                    continue
                i,j=a[0],b[0]
                g=pool._gate(True,(i,0),(j,0)) if i and j else i or j
                A[p]=(g,a[1]+b[1])
            else:
                pairs=[(r[0],r[1]+edge.shift-fee) for r,edge in [(a,x),(b,y)] if r is not None]
                if len(pairs)<2:
                    A[p]=pairs[0] if pairs else None
                    continue
                mn=min(v for k,v in pairs)
                g=pool._gate(False,*[(k,v-mn) for k,v in pairs])
                A[p]=(g,mn)
        x=A[c.root.proof]
        return None if x is None else (x[0],x[1]+c.root.shift)
    for no in conditions:
        if no not in roots:roots[no]=build(no)
    w['requests']=len(roots)-1
    live=set()
    stack=[g[0] for g in roots.values() if g]
    while stack:
        i=stack.pop()
        if i and i not in live:
            live.add(i)
            stack.extend(g for g,v in pool.gates[i][1:])
    pool.pool.clear()
    return cdf(pool,sorted(live),[roots[q] for q in conditions],cap,w)

def cdf(pool,live,roots,cap,w):
    from route_masks import indices
    n=len(pool.gates)
    demand=[0]*n
    sizes=[0]*n
    total=[1]*n
    w.charge('coefficients',len(live)+1,2000000)
    for i in live:
        op,(x,u),(y,v)=pool.gates[i]
        sizes[i]=sizes[x]+sizes[y] if op else max(sizes[x]+u,sizes[y]+v)
        total[i]=total[x]*total[y] if op else total[x]+total[y]
        if sizes[i]>8192 or total[i].bit_length()>8192:raise OverflowError('degree or bits')
    def add(i,a,b):
        a=max(a,0)
        b=min(b,sizes[i]-1)
        if b<a:return
        new=((1<<(b-a+1))-1)<<a
        w.charge('coefficients',(new&~demand[i]).bit_count(),2000000)
        demand[i]|=new
    for root in roots:
        if root:
            i,k=root
            assert k+sizes[i]<=8192
            add(i,cap-k,cap-k)
    for i in reversed(live):
        op,(x,u),(y,v)=pool.gates[i]
        w.charge('live',1)
        for t in indices(demand[i]):
            if op:
                add(x,t-sizes[y],t)
                add(y,t-sizes[x],t)
            else:
                add(x,t-u,t-u)
                add(y,t-v,t-v)
    values=[None]*n
    def bound(i,t):
        if t<0:return 0
        if t>=sizes[i]:return total[i]
        return values[i][t]
    for i in live:
        w.charge('live',1)
        op,(x,u),(y,v)=pool.gates[i]
        a,b=sizes[x],sizes[y]
        row=values[i]={}
        if op:
            assert u==v==0
            for t in indices(demand[i]):
                low,high=max(0,t-b+1),min(a,t)
                w.charge('pairs',high-low+1+int(t>=b))
                prev=bound(x,low-1)
                z=prev*total[y] if t>=b else 0
                for j in range(low,high+1):
                    term=bound(x,j)
                    z+=(term-prev)*bound(y,t-j)
                    prev=term
                row[t]=z
        else:
            for t in indices(demand[i]):
                w.charge('sums',2)
                row[t]=bound(x,t-u)+bound(y,t-v)
        assert all(0<=z<=total[i] for z in row.values())
    return [(total[r[0]],bound(r[0],cap-r[1])) if r else (0,0) for r in roots]

def joint(index,events,r):
    conditions=list(avoid(index,events))
    both=[]
    for c,limit,key in zip(index.circuits,index.bounds,['left','right']):
        gc.collect()
        w=r[key]=Budget()
        w.charge('live',128)
        both.append(solve(c,limit,conditions,w))
    hits=r['intersections']=[intersection(x,y) for x,y in zip(*both)]
    exact=r['exact']=hits.copy()
    for i in range(len(events)):
        for j in range(len(exact)):
            if not (j>>i&1):exact[j]-=exact[j|(1<<i)]
    assert min(exact)>=0 and sum(exact)==hits[0]
    return exact

def real():
    def read(path):return next(z for z in map(json.loads,(E.parent/path).read_text().splitlines()) if z.get('key')==16)
    z=read('buffer881/data.log')
    data=read('unique914/main.log')
    assert data['summary']['actual']==data['summary']['ambiguous']==6
    route,chunks,r=setup(z)
    events=[]
    for t in data['found']:
        need=set(t['needs'])
        js={j for j,(_,q,n) in enumerate(chunks) if set(q)-{TRUE} and set(q)-{TRUE}<=need}
        assert set().union(*(set(chunks[j][1]) for j in js))-{TRUE}==need
        assert js<=set(t['active'])
        events.append(js)
    r['events']=list(map(sorted,events))
    try:
        r['tier']=tier=1
        d=r['distance']
        idx=Pivot(route.start,route.end,route.rows,chunks,d//2,(d+1)//2,r,events,tier)
        x=joint(idx,events,r)
        assert sum(x)==read('native894/sweep.log')['volume']
        samples=read('choose898/main.log')
        for tag in ['zero','old','size']:
            for s in samples[tag]['samples']:
                mask=sum(1<<i for i,ids in enumerate(events) if ids<=set(s['active']))
                assert x[mask]
        r['union']=sum(x[1:])
    except OverflowError as exc:r['error']=str(exc)
    print(json.dumps(r,sort_keys=True))
if __name__=='__main__':real()
