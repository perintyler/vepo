from collections import Counter
from math import inf
from row_hint import _dist,Answer

def stairs(g,I,P,wt,c):
    # Revealed DAG includes pending as empty rows. Unreachable rows allowed.
    ds=[_dist(g,s) for s in I]
    c['bfs']=sum(len(g[v]) for d in ds for v in d)
    c['n']=len(g)
    c['m']=sum(map(len,g.values()))
    c['width']=len(P)
    heads=tuple(v for j,v in enumerate(I) if v not in ds[1-j])
    both=len(heads)==2
    if both and any((p in ds[0])!=(p in ds[1]) for p in P):
        c['heads']=1
        return
    common=ds[0].keys()&ds[1].keys()
    if not common:
        c['absent']=1
        return Answer(heads,None,None)
    weights=[wt]+([(1,1)] if both and wt[0]!=wt[1] else [])
    best=[min((w[0]*ds[0][x]+w[1]*ds[1][x],x) for x in common) for w in weights]
    result=Answer(heads,best[-1][1] if both else None,best[0][1])
    if not P:
        return result
    exits=[[p for p in d if p in P] for d in ds]
    near=[d[ps[0]]+1 if ps else inf for d,ps in zip(ds,exits)]
    for w,(cost,key) in zip(weights,best):
        if sum(x*y for x,y in zip(w,near))<=cost:
            c['fresh']=1
            return
    # Avoid constructing reverse index unless a real threat remains.
    raw=[{},{}]
    for s in [0,1]:
        t=1-s
        ps=exits[s]
        if not ps:
            continue
        chain=set()
        v=I[t]
        while True:
            chain.add(v)
            if len(g[v])!=1:
                break
            v=g[v][0]
        miss=next((j for j,p in enumerate(ps) if p not in ds[t]),len(ps))
        rank=[0]*len(g)
        for p in ps:
            rank[ds[s][p]]+=1
        for j in range(1,len(rank)):
            rank[j]+=rank[j-1]
        for w,(cost,key) in zip(weights,best):
            a,b=w[s],w[t]
            if a*near[s]>cost:
                continue
            for x,y in ds[t].items():
                if x==key or x in heads:
                    continue
                k=(cost-b*y-(x>key))//a-1
                if k<0 or not (r:=rank[min(k,len(g)-1)]):
                    continue
                c['requests']+=1
                if x in chain and r<=miss:
                    c['chain']+=1
                    continue
                raw[s].setdefault(key,[]).append((x,r,b*y,a,b*ds[t][key]))
    if not any(raw):
        return result
    rev={v:[] for v in g}
    for v in g:
        for u in g[v]:
            rev[u].append(v)
    c['reverse']=c['m']
    suffix={}
    needed=[{},{}]
    for s,table in enumerate(raw):
        for key,demands in table.items():
            if key not in suffix:
                d=_dist(rev,key)
                suffix[key]=d
                c['suffix']+=sum(len(rev[v]) for v in d)
            for x,r,charge,a,offset in demands:
                if (charge,x)<(offset+a*suffix[key].get(x,inf),key):
                    needed[s][x]=max(needed[s].get(x,0),r)
                else:
                    c['discarded']+=1
    if not any(needed):
        return result
    count={v:len(row) for v,row in g.items()}
    order=[v for v in g if not count[v]]
    for v in order:
        for u in rev[v]:
            count[u]-=1
            if count[u]==0:
                order.append(u)
    assert len(order)==len(g)
    c['sort']=c['m']
    for s,need in enumerate(needed):
        if not need:
            continue
        c['requested']+=len(need)
        inherited={}
        kept=[]
        c['maxpass']+=c['m']
        for x in order:
            r=need.get(x,0)
            q=max((inherited[p] for p in g[x]),default=0)
            inherited[x]=max(q,r)
            if r>q:
                kept.append(x)
        c['kept']+=len(kept)
        # Bucket the demands, avoiding comparison sorting.
        ps=exits[s]
        buckets=[[] for _ in range(len(ps)+1)]
        for x in kept:
            buckets[need[x]].append(x)
        kept=[x for bucket in reversed(buckets) for x in bucket]
        for j in range(0,len(kept),64):
            block=kept[j:j+64]
            live={x:1<<k for k,x in enumerate(block)}
            for v in reversed(order):
                if bits:=live.get(v,0):
                    c['propagate']+=len(g[v])
                    for y in g[v]:
                        live[y]=live.get(y,0)|bits
            lim=len(block)
            for i,p in enumerate(ps):
                while lim and need[block[lim-1]]<=i:
                    lim-=1
                if not lim:
                    break
                mask=(1<<lim)-1
                if live.get(p,0)&mask!=mask:
                    c['attack']+=1
                    return
    return result
