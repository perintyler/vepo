"""Independent literal trie insertion and counters. No timings."""
from itertools import product
from collections import Counter,defaultdict
def direct(rows):
    # Each live prefix records all immediate child bytes inserted so far.
    links={}
    fresh=retained=routed=0
    for row in rows:
        for j,c in enumerate(row):
            u=row[:j]
            if u not in links:break
            fresh+=1
            if len(links[u])>1:routed+=1
            else:retained+=1
            if c not in links[u]:break
        for j,c in enumerate(row):links.setdefault(row[:j],set()).add(c)
    assert fresh==retained+routed
    return links,fresh,retained,routed
def branch(rows):
    freq=defaultdict(Counter);run={};start={}
    for row in rows:
        for j,c in enumerate(row):
            u=row[:j]
            if u not in start:start[u]=c
            if start[u]==c:run[u]=run.get(u,0)+1
            else:start[u]=None
            freq[u][c]+=1
    br={u:counts for u,counts in freq.items() if len(counts)>1}
    lo=hi=route=0
    for u,v in br.items():
        total=sum(v.values())
        lo+=total-max(v.values())-1
        hi+=total-2
        route+=total-run[u]-1
    return br,lo,hi,route
def order(rows,fast,depth=0):
    # Change only the order of arrivals in the workload model.
    if depth==len(rows[0]):return rows
    children=defaultdict(list)
    for row in rows:children[row[depth]].append(row)
    groups=[order(g,fast,depth+1) for g in children.values()]
    groups.sort(key=len,reverse=True)
    if fast and len(groups)>1:
        return [g[0] for g in groups]+[x for g in groups for x in g[1:]]
    return [x for g in groups for x in g]
def paths(rows):
    return {x[:i+1] for x in rows for i in range(len(x))}
def check(rows):
    N=len(rows);L=len(rows[0]);D=len(set(rows))
    edges,P,R,H=direct(rows)
    br,lo,hi,route=branch(rows)
    assert route==H and lo<=route<=hi
    T=paths(rows);V=len(T)-L
    assert P+V==(N-1)*L+D-1
    B=sum(map(len,br.values()))
    assert B==len(br)+D-1
    anchor=rows[0];h=sum(anchor[:j] in br for j in range(L))
    literals=B-h;unary=V-literals
    assert sum(len(x) for x in edges.values())==len(T)
    assert P+unary==(N-1)*L-(len(br)-h)
    for which in [rows[:1],rows[::2],rows]:
        W=paths(which)
        assert P+len(W)-L==(N-1)*L+D-1-len(T-W)
        assert D-len(set(which))<=len(T-W)<=(D-len(set(which)))*L
    return P,R,H,literals,unary,lo,hi
def exhaustive():
    classes={}; cases=0
    for n in range(1,6):
        for rows in product(list(product(range(3),repeat=2)),repeat=n):
            P,R,H,B,U,lo,hi=check(rows);cases+=1
            k=tuple(sorted(rows))
            if k not in classes:classes[k]=[lo,hi,H,H]
            a=classes[k]
            assert a[:2]==[lo,hi]
            a[2]=min(a[2],H);a[3]=max(a[3],H)
    for k,(lo,hi,m,M) in classes.items():
        assert (lo,hi)==(m,M)
        assert direct(order(k,True))[3]==M and direct(order(k,False))[3]==m
    print("small",cases,"multisets",len(classes),"demand selections",cases*3)
def cubes():
    for L in range(1,11):
        rows=list(product((0,1),repeat=L))
        n=len(rows)
        fast=check(order(rows,True));slow=check(order(rows,False))
        assert fast[1]==n-1 and slow[1]==n*L//2
        print("cube",L,n,"fresh",fast[0],"stored min,max",fast[1],slow[1],"literal,unary",*fast[3:5])
if __name__=='__main__':
    exhaustive();cubes()

