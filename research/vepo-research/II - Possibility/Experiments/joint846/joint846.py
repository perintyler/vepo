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

def solve(x,y,B,F,K,w):
    try:return compile2(x,y,B,F,K,w)
    except Infeasible:return {}

def compile2(x,y,B,F,K,w):
    r,pay,flags=combined(x,y,B,F,K,w)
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
    unit={(0,0):1}
    def add(tab,edges,L,R=unit):
        (i,f),(j,g)=edges
        assert bool(i)==bool(j)
        if not i:return
        w.charge('arrivals',1,2000000)
        out=tab.setdefault((i,j),{})
        w.charge('writes',len(L)*len(R),2000000)
        for (a,b),m in L.items():
            for (c,d),n in R.items():
                k=(a+c+f,b+d+g)
                v=out.get(k,0)+m*n
                if v.bit_length()>8192:raise OverflowError('bits')
                out[k]=v
        w.charge('live',1)
    def join(l,r):
        tab={}
        for i,L in l.items():
            w.charge('products',len(r),2000000)
            for j,R in r.items():
                edges=[dd.minimum([([(u,0),(v,0)],0)]) for u,v in zip(i,j)]
                add(tab,edges,L,R)
        return tab
    for c in sorted(map(sorted,rows)):
        n,f=dd.clause(c)
        if not n:raise Infeasible('clause')
        put({(n,n):{(f,f):1}})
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
                    add(tab,edges,L)
            else:
                edges=[dd.minimum([([a],c[-i]),([b],c[i])]) for (a,b),c in zip(pairs,cost)]
                add(tab,edges,L)
        put(tab,t)
    ans={(1,1):{base:1}}
    for data in sorted(buckets[-1],key=lambda d:len(d[1,1])):ans=join(ans,data)
    return ans[1,1]
