from edges323 import *
def study(R,w):
    if R is None:return (0,0,0,0),[]
    G=graph322(support(R),R,3)
    local=Work()
    order,width=order322(G,True,local)
    for k,n in local.items():w.charge(k,n)
    parts=split(R,w)
    return (max(width,default=0),sum(2<<d for d in width),max([len(support(r))for r in parts]or [0]),len(parts)),[v for v in order if v>0]
def reachscore(V,C,w):
    G={i:set()for i in V}
    for c in C:
        if len(c)==2 and c[0]<0<c[1]:G[-c[0]].add(c[1])
    reach=reachable(G,Work())
    back=Counter(j for r in reach.values()for j in r)
    w.charge("score",sum(map(len,reach.values())))
    return sorted(V,key=lambda i:(min(len(reach[i]),back[i]),len(reach[i])*back[i],-i),reverse=True)
def branches(C,v,w):
    for x in (v,-v):yield restrict(C,[x],w)[0]
def score(row):
    return sum(z[1]for z in row),max(z[0]for z in row)
def root324(V,C):
    w=Work()
    base,order=study(C,w)
    freq=Counter(abs(i)for c in C for i in c)
    candidates=list(dict.fromkeys([i for i,k in freq.most_common(12)]+order[-12:]+reachscore(V,C,w)[:12]))
    print("base",base,"probes",len(candidates))
    results=[]
    for v in candidates:
        row=[study(R,w)[0]for R in branches(C,v,w)]
        results.append((score(row),v,row))
    for i,x in enumerate(sorted(results)):
        if i<8 or i==len(results)-1:print('probe',x)
    print('root',w,flush=True)
    return min(results)[1]
def frontier(C,v):
    w=Work()
    heap=[]
    def enqueue(R,path):
        if R:
            metric,order=study(R,w)
            heappush(heap,(-metric[1],path,metric,R,order))
    for x,R in zip((v,-v),branches(C,v,w)):enqueue(R,(x,))
    finished=[]
    orders=2
    while heap:
        _,path,metric,sub,order=heappop(heap)
        if len(path)>=4 or orders+14>110:
            finished.append((metric,path));continue
        probes=sorted(set(order[-6:]+reachscore(support(sub),sub,w)[:1]))
        options=[]
        for u in probes:
            pair=list(branches(sub,u,w))
            measures=[study(r,w)for r in pair]
            orders+=2
            options.append((score([m[0]for m in measures]),u,pair,measures))
        z,u,pair,measures=min(options)
        print("choice",path,metric,u,z)
        for x,R,(m,L)in zip((u,-u),pair,measures):
            if R:heappush(heap,(-m[1],path+(x,),m,R,L))
    print("finish",len(finished),sum(m[1]for m,p in finished),sorted(finished,reverse=True)[:6],w)
if __name__=='__main__':
    V,C=reduced322()
    v=root324(V,C)
    frontier(C,v)
