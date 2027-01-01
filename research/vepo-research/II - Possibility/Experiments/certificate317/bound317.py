from proof317 import *
def allpaths(G,w):
    reach={}
    for i in G:
        seen={i};stack=[i]
        while stack:
            u=stack.pop()
            w.add('bfs',len(G[u]))
            for v in G[u]:
                if v not in seen:stack.append(v);seen.add(v)
        reach[i]=seen
    assert sum(map(len,reach.values()))<=200000
    return reach
def lower(d,u,w):
    P=dict(enumerate(d['p'],1))
    V,C,_=simplify(P,d['c'],set(P.values())-u,w)
    H=horn(V,C,w)
    R=allpaths(H,w)
    strict=[]
    for i,L in R.items():
        for j in L:
            if i!=j and V[i]==V[j]:
                w.add('interval',len(L))
                if len({V[x]for x in L if j in R[x]})>8:strict.append((i,j))
    chain=next((a,b,c)for a,b in strict for x,c in strict if b==x)
    p=V[chain[0]]
    print("extra",p,chain,len(strict))
    n={p0:1+int(p0 in u)+int(p0==p)for p0 in set(P.values())}
    first={i:0 for i in V}
    last={i:n[f]-1 for i,f in V.items()}
    order={(i,j):0 for i,L in R.items()for j in L if V[i]==V[j]}
    order.update(dict.fromkeys(strict,1))
    changed=True
    while changed:
        changed=False
        w.add('passes',len(order))
        for (i,j),delta in order.items():
            if first[j]+delta>first[i]:
                first[i]=first[j]+delta;changed=True
            if last[i]-delta<last[j]:
                last[j]=last[i]-delta;changed=True
            assert first[i]<=last[i] and first[j]<=last[j]
    W={}
    G={}
    for f,c in n.items():
        for t in range(c):
            G[f,t]={(f,k)for k in range(t)}
            if t==c-1:
                W[f,t]=sum(b for g,b in d['b'][f]if g>=0)
            else:
                W[f,t]=sum(b for g,b in d['b'][f]if g==0 or (g<0 and first[-g]>t)or(g>0 and last[g]<=t))
    for i,L in R.items():
        for j in L:G[V[i],last[i]].add((V[j],first[j]))
    assert len(G)==167
    R=allpaths(G,w)
    x=(104,1)
    heavy={i for i in R[x]if x in R[i]}
    assert len(heavy)==6
    weights=[]
    for i in G.keys()-heavy:
        # Intersection of upstream and downstream sets if merged.
        group={k for k in R[x]|R[i]if x in R[k]or i in R[k]}
        if len(group)==len({f for f,t in group})<=8:
            weights.append((sum(W[j]for j in group),i))
    print("weight",sum(W.values()),sum(W[j]for j in heavy),min(weights),w)
    return min(weights)[0]
if __name__=='__main__':
    d=json.loads(Path(sys.argv[1]).read_bytes())
    U=[[17,28,97,104,131,141,142,149,154,158,160,165,179,188,191],[17,28,104,117,131,141,142,149,154,158,160,165,179,188,191]]
    for u in U:lower(d,set(u),Cost())
