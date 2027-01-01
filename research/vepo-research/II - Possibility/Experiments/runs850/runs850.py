from heapq import heappush,heappop

def sweep(items,w):
    if len(items)<2:return items
    w.charge('order',len(items)*len(items).bit_length())
    events={}
    for l,h,s in items:
        events.setdefault(l,[]).append((s,h))
        events.setdefault(h+1,[])
    cuts=sorted(events)
    active=[]
    result=[]
    best=None
    for a,b in zip(cuts,cuts[1:]):
        for r in events[a]:heappush(active,r)
        while active and active[0][1]<a:heappop(active)
        if not active:continue
        s=active[0][0]
        start=a if best is None else max(a,s-best+1)
        if start>=b:continue
        if result and result[-1][2]==s and result[-1][1]+1==start:start=result.pop()[0]
        result.append((start,b-1,s))
        best=s-b+1
    return result
from radius848 import prune,insert,labels,valid
from effect_prices import witness
from effect_spectrum import Budget,formula,Counter
from nearest_reduce import Infeasible,reduce_formula,elimination_order
from response_diagram import Responses

def combined(x,y,B,F,K,w):
    r,a,flags=formula(x,B,F,{},K,w)
    q,b,ignored=formula(y,B,F,{},K,w)
    assert x.keys()==y.keys()
    start=max([*x,*a,*flags,*[abs(i) for c in r for i in c]],default=0)+1
    def move(t):
        i=abs(t)
        if i in x:return -t if x[i]!=y[i] else t
        return (i+start)*(1 if t>0 else -1)
    tail={frozenset(map(move,c)) for c in q if not any(abs(t) in ignored for t in c)}
    return r|tail,(a,set(map(move,b))),flags

def solve(x,y,B,F,K,shared,w):
    try:return compile2(x,y,B,F,K,shared,w)
    except Infeasible:return {}

def compile2(x,y,B,F,K,shared,w):
    r,pay,flags=combined(x,y,B,F,K,w)
    if shared:
        r={c for c in r if not any(abs(t) in flags for t in c)}
        flags={i:i for i in x}
    rows,V,fixed,rep=reduce_formula(r,set(flags),w)
    seq=elimination_order(rows,V,rep,w,2)
    base=tuple(len(p&fixed) for p in pay)
    cost=[Counter(rep[abs(t)]*(1 if t>0 else -1) for t in p if abs(t) in rep) for p in pay]
    dd=Responses(seq,w)
    buckets=[[] for _ in range(len(seq)+1)]
    def put(tab,after=-1):
        if not tab:raise Infeasible('empty')
        w.charge('factors',1,2000000)
        level=min(dd.level[n] for key in tab for n in key)
        assert level>after
        buckets[level].append(tab)
    entries=[]
    links=[]
    def create(intervals,incoming):
        w.charge('proof',1,200000)
        w.charge('retain',len(intervals),2000000)
        links.append(incoming)
        entries.append(intervals)
        return len(entries)-1
    def leaf(a,b):return create([(a,a,a+b)],())
    unit=leaf(0,0)
    def add(tab,edges,L,R=unit,mark=0):
        (i,f),(j,g)=edges
        assert bool(i)==bool(j)
        if not i:return
        w.charge('arrivals',1,2000000)
        tab.setdefault((i,j),[]).append((L,R,f,g,mark))
    def clean(tab):
        result={}
        for key,arcs in tab.items():
            items=[]
            for L,R,f,g,mark in arcs:
                size=len(entries[L])*len(entries[R])
                w.charge('pairs',size)
                if len(items)+size>100000:raise OverflowError('sweep scratch')
                for a,b,s in entries[L]:
                    for c,d,t in entries[R]:items.append((a+c+f,b+d+f,s+t+f+g))
            result[key]=create(sweep(items,w),arcs)
        return result
    def step(k,u,total):
        for L,R,f,g,mark in links[k]:
            w.charge('search',len(entries[L])*len(entries[R]))
            for a,b,s in entries[L]:
                for c,d,t in entries[R]:
                    if a+c<=u-f<=b+d and s+t+f+g==total:
                        h=max(a,u-f-d)
                        return mark,(L,h,s),(R,u-f-h,t)
        raise AssertionError('trace')
    def trace(root,u,total):
        stack=[(root,u,total)]
        m=0
        while stack:
            k,i,s=stack.pop()
            w.charge('trace',1,2000000)
            if links[k]:
                mark,left,right=step(k,i,s)
                m|=mark
                stack.extend([left,right])
            else:assert entries[k]==[(i,i,s)]
        return m
    def join(l,r):
        tab={}
        for i,L in l.items():
            w.charge('products',len(r),2000000)
            for j,R in r.items():
                edges=[dd.minimum([([(u,0),(v,0)],0)]) for u,v in zip(i,j)]
                add(tab,edges,L,R)
        return clean(tab)
    for c in sorted(map(sorted,rows)):
        n,f=dd.clause(c)
        if not n:raise Infeasible('clause')
        put({(n,n):leaf(f,f)})
    for t,i in enumerate(seq):
        parts=buckets[t]
        buckets[t]=[]
        if not parts:parts=[{(1,1):unit}]
        while len(parts)>1:
            w.charge('sort',len(parts))
            parts.sort(key=len,reverse=True)
            parts.append(join(parts.pop(),parts.pop()))
        tab={}
        for key,L in parts[0].items():
            pairs=[dd.split(n,t) for n in key]
            if i in V:
                for sign,which in [(-i,0),(i,1)]:
                    edges=[(p[which][0],p[which][1]+c[sign]) for p,c in zip(pairs,cost)]
                    add(tab,edges,L,mark=1<<i if sign>0 else 0)
            else:
                edges=[dd.minimum([([a],c[-i]),([b],c[i])]) for (a,b),c in zip(pairs,cost)]
                add(tab,edges,L)
        put(clean(tab),t)
    ans={(1,1):leaf(*base)}
    for data in sorted(buckets[-1],key=lambda d:sum(h-l+1 for l,h,s in entries[d[1,1]])):ans=join(ans,data)
    root=ans[1,1]
    runs=entries[root]
    front=[(i,s-i,0) for l,h,s in runs for i in range(l,h+1)]
    a,b,_=min(front,key=lambda t:(max(t[:2]),sum(t[:2]),t[0]))
    m=trace(root,a,a+b)
    def value(t):
        if t in rep:return bool(m>>abs(rep[t])&1)==(rep[t]>0)
        return t in fixed
    delta={j for i,j in flags.items() if value(i)}
    return dict(runs=runs,radius=max(a,b),pair=[a,b],front=[(a,b) for a,b,_ in front],delta=sorted(delta))

def recover(x,y,B,F,K,shared,z):
    obs={i:q for i,(_,q,v) in enumerate(K)}
    change=set(z['delta'])
    if shared:
        final={i:x[i]!=(i in change) for i in x}
        active=labels(final,obs)
        hard=set(F)|{(i if v else -i,) for i,v in final.items()}
    else:
        active=labels(x,obs)^change
        hard=F
    states=[]
    work=[]
    for donor,d in zip([x,y],z['pair']):
        cost,start,end,w=witness(donor,B,hard,{},K,labels(donor,obs)^active,d)
        assert valid(start,B) and valid(end,hard)
        assert labels(start,obs)==labels(donor,obs) and labels(end,obs)==active
        assert sum(start[i]!=end[i] for i in x)==d
        states.append((start,end))
        work.append(w)
    (A,L),(D,R)=states
    z.update(bits=[[i for i in sorted(v) if v[i]] for v in (A,D,L,R)],active=sorted(active),
             gap=sum(L[i]!=R[i] for i in x),check=work)
