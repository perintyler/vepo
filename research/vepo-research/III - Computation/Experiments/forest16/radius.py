"""Offline rounding of an integral boundary selection. Vertices numbered 0..n-1.
Edges are (earlier, later, payload bytes, reward). No floating arithmetic.
"""
from collections import Counter

def bounded(n, edges, L=6, num=2, den=13, audit=None):
    m=len(edges)
    work=Counter()
    incidence=[[] for _ in range(n)]
    balance=[0]*n
    for i,(a,b,w,p) in enumerate(edges):
        assert 0<=a<b<n and min(w,p)>=0
        incidence[a].append(i)
        incidence[b].append(i)
        balance[a]+=p
        balance[b]-=p
    for row in incidence:
        row.sort(key=lambda i:(edges[i][2],i), reverse=True)
    marked={row[0] for row in incidence if row}
    adj=[[] for _ in range(n)]
    for i in sorted(marked):
        a,b,*_=edges[i]
        adj[a].append(b)
        adj[b].append(a)
    pairs=[[] for _ in edges]
    for row in incidence:
        rest=[i for i in row if i not in marked]
        for i,j in zip(rest[::2],rest[1::2]):
            pairs[i].append(j)
            pairs[j].append(i)
    palette=[-1]*m
    classes=[set() for _ in range(3)]
    for i in range(m):
        if i in marked: continue
        assert len(pairs[i])<=2
        palette[i]=min({0,1,2}-{palette[j] for j in pairs[i]})
        classes[palette[i]].add(i)
    # Parent, depth, closed-open Euler intervals and truncated propagation.
    depth=[0]*n
    parent=[-1]*n
    enter=[-1]*n
    stop=[-1]*n
    root=[-1]*n
    order=[]
    for x in range(n):
        if enter[x]>=0: continue
        stack=[(x,x)]
        while stack:
            v,u=stack.pop()
            if u<0:
                stop[v]=len(order)
                continue
            assert enter[v]<0
            enter[v]=len(order)
            order.append(v)
            root[v]=x
            parent[v]=u
            if v!=u: depth[v]=depth[u]+1
            stack.append((v,-1))
            for y in adj[v]:
                if y!=u: stack.append((y,v))
    assert len(marked)==n-len(set(root))
    assert 0<num<den and L>=0
    def inside(v,y):
        return enter[v]<=enter[y]<stop[v]
    def ancestors(x):
        for k in range(L+1):
            yield x,k
            if x==parent[x]: break
            x=parent[x]
    # Scale coefficients by b^(2L). Only the first 2L powers are needed.
    coeff=[(-num)**i*den**(2*L-i) for i in range(2*L+1)]
    work['power_bits']=coeff[0].bit_length()
    pending=[[] for _ in range(n)]
    advantage=[0]*n
    for x in range(n):
        for v,k in ancestors(x):
            advantage[v]+=balance[x]*coeff[k]
            work['linear']+=1
    for i,j,w,p in edges:
        if enter[i]>enter[j]: i,j=j,i
        # At the later vertex's ancestors the earlier vertex is already fixed,
        # unless both endpoints are in the same subtree.
        z=None
        for v,k in ancestors(j):
            if inside(v,i):
                z=v
                break
            pending[i].append((v,-p*coeff[k]))
        if z is None:
            if root[i]==root[j]: work['cross_omitted']+=1
            continue
        # k is the distance of j to the common ancestor.
        for v,h in ancestors(i):
            if v==z: break
            pending[z].append((v,-p*coeff[k+h]))
    sign=[0]*n
    for v in order:
        if audit: audit(v,advantage[v],sign,parent,depth,order)
        sign[v]=1 if advantage[v]>=0 else -1
        for u,c in pending[v]:
            assert enter[u]>enter[v]
            advantage[u]+=c*sign[v]
            work['events']+=1
    assert work['events']<=2*(L+1)*m
    work['max_bits']=max((abs(s).bit_length() for s in advantage),default=0)
    cut={i for i,(i0,j0,_,_) in enumerate(edges) if sign[i0]>0>sign[j0]}
    return marked,cut,classes,work

