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

def solve(x,y,B,F,K,w,limits):
    try:return compile2(x,y,B,F,K,w,limits)
    except Infeasible:return {}

def compile2(x,y,B,F,K,w,limits):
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
    unit=(0,0,0)
    nodes=[None]
    pool={}
    span=[0]
    def intern(prod,a,b):
        key=(prod,min(a,b),max(a,b))
        if key not in pool:
            w.charge('gates',1,200000)
            pool[key]=len(nodes)
            nodes.append(key)
            u,v=span[a[0]]+a[1],span[b[0]]+b[1]
            span.append(u+v if prod else max(u,v))
        return pool[key]
    def add(tab,edges,L,R=unit):
        (i,f),(j,g)=edges
        assert bool(i)==bool(j)
        if not i:return
        w.charge('arrivals',1,2000000)
        p,a,b=L
        q,c,d=R
        node=intern(True,(p,0,0),(q,0,0)) if p and q else p or q
        x,y=a+c+f,b+d+g
        if (i,j) in tab:
            other,u,v=tab[i,j]
            h,k=min(x,u),min(y,v)
            node=intern(False,(node,x-h,y-k),(other,u-h,v-k))
            x,y=h,k
        tab[i,j]=(node,x,y)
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
        put({(n,n):(0,f,f)})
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
    ans={(1,1):(0,*base)}
    for data in sorted(buckets[-1],key=lambda d:span[d[1,1][0]]):ans=join(ans,data)
    p,x,y=ans[1,1]
    low,high=limits
    need={}
    def request(i,a,b):
        m=span[i]
        if a<0 and b>m:return
        u,v=need.get(i,(-1,m+1))
        need[i]=(max(u,min(m,a)),min(v,max(b,0)))
    request(p,low-x,high-x)
    if not need:return {}
    uses=Counter()
    for i in range(len(nodes)-1,0,-1):
        if i not in need:continue
        a,b=need[i]
        op,L,R=nodes[i]
        for j,d,_ in (L,R):
            request(j,a-d,b-(span[i]-span[j] if op else d))
            uses[j]+=1
    tabs={0:{(0,0):1}}
    for i in sorted(need):
        if not i:continue
        w.charge('live',1)
        a,b=need[i]
        op,L,R=nodes[i]
        row=tabs[i]={}
        def emit(k,j,n):
            if a<k<b:return
            if (k,j) not in row:w.charge('cells',1,2000000)
            n+=row.get((k,j),0)
            if n.bit_length()>8192:raise OverflowError('bits')
            row[k,j]=n
        if op:
            G=tabs[L[0]];H=tabs[R[0]]
            w.charge('pairs',len(G)*len(H))
            for (l,m),n in G.items():
                for (s,t),v in H.items():emit(l+s,m+t,n*v)
        else:
            for j,d,e in (L,R):
                G=tabs.get(j,{})
                w.charge('extend',len(G))
                for (l,m),n in G.items():emit(l+d,m+e,n)
        for j,d,e in (L,R):
            uses[j]-=1
            if not uses[j]:tabs.pop(j,None)
    return {(l+x,m+y):n for (l,m),n in tabs[p].items() if l+x<=low or l+x>=high}
