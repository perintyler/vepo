from intern321 import *
from heapq import heappush,heappop
from itertools import combinations
def graph322(V,C,t):
    G={i:set()for i in V}
    for j,c in enumerate(C,1):
        X=[abs(i)for i in c]
        if len(X)>t:
            G[-j]=set(X)
            for i in X:G[i].add(-j)
        else:
            for i in X:G[i].update(set(X)-{i})
    return G
def order322(G,fill,w):
    G={v:set(row)for v,row in G.items()}
    heap=[];rank={}
    def add(v):
        N=G[v];d=len(N)
        score=d
        if fill:
            w.charge('rank',d)
            score=d*(d-1)-sum(len(G[i]&N)for i in N)
        entry=score,d,v
        rank[v]=entry
        heappush(heap,entry)
        w.charge("updates",1,1000000)
    for v in G:add(v)
    order=[];width=[]
    while G:
        while True:
            z=heappop(heap)
            v=z[2]
            if z==rank.get(v):break
        del rank[v]
        N=G.pop(v)
        order.append(v);width.append(len(N))
        affected=set(N)
        w.charge("pairs",len(N)**2)
        for i,j in combinations(sorted(N),2):
            if i not in G[j]:
                if fill:affected.update(G[i]&G[j])
                G[i].add(j);G[j].add(i)
                w.charge('edges',2,1000000)
        for i in N:G[i].remove(v)
        for i in affected-{v}:add(i)
    return order,width
def reduced322():
    w=Work()
    V,C=quotient(*inputs(),w)
    return V,reduce321(V,C,w)
if __name__=='__main__':
    V,C=reduced322()
    print("clauses",len(V),Counter(map(len,C)))
    for t in (100,1,2,3,4,5,6):
        G=graph322(V,C,t)
        for fill in (False,True):
            w=Work()
            try:
                order,width=order322(G,fill,w)
                print(t,fill,len(G),max(width),sum(2<<d for d in width),Counter(d for d in width if d>15).most_common(5),w,flush=True)
            except OverflowError as e:print("cap",t,fill,e,w)
