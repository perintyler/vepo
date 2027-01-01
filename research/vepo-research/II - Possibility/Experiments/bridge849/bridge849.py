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
    if max(V,default=0)>=8192:raise OverflowError('mask')
    unit=[(0,0,0)]
    def add(tab,edges,L,R=unit,mark=0):
        (i,f),(j,g)=edges
        assert bool(i)==bool(j)
        if not i:return
        w.charge('arrivals',1,2000000)
        row=tab.setdefault((i,j),{})
        w.charge('pairs',len(L)*len(R))
        for a,b,m in L:
            for u,v,s in R:insert(row,a+u+f,b+v+g,m|s|mark)
    def clean(tab):return {k:prune(v,w) for k,v in tab.items()}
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
        put({(n,n):[(f,f,0)]})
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
    ans={(1,1):[(*base,0)]}
    for data in sorted(buckets[-1],key=lambda d:len(d[1,1])):ans=join(ans,data)
    front=ans[1,1]
    a,b,m=min(front,key=lambda t:(max(t[:2]),sum(t[:2]),t[0]))
    def value(t):
        if t in rep:return bool(m>>abs(rep[t])&1)==(rep[t]>0)
        return t in fixed
    delta={j for i,j in flags.items() if value(i)}
    return dict(radius=max(a,b),pair=[a,b],front=[(a,b) for a,b,_ in front],delta=sorted(delta))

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
