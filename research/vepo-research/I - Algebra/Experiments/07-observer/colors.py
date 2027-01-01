"""Distances by breadth first exploration for graph observations, independent of the hull code."""
from collections import deque
from itertools import product,combinations
from math import inf
from fractions import Fraction as Q
from functools import lru_cache

def observe(graph,colors,word):
    def row(x):
        todo=deque([x])
        out={x:0}
        while todo:
            v=todo.popleft()
            for p in graph[v]:
                if p not in out:
                    out[p]=out[v]+1
                    todo.append(p)
        return out
    d=list(map(row,word))
    cost,v=min((sum(r.get(t,inf) for r in d),t) for t in graph)
    return None if cost==inf else (cost,v,colors[v])

def probe(graph,colors,word,root,value,fee):
    # Each query leaf points directly at its designated old origin and
    # along a path to the fresh rival. Only one path needs extra edges.
    graph=graph.copy()
    colors=colors.copy()
    assert root not in graph
    graph[root]=()
    colors[root]=value
    n=10000
    end=root
    for _ in range(fee):
        graph[n]=(end,)
        colors[n]=0
        end=n
        n+=1
    leaves=[]
    for j,origin in enumerate(word):
        graph[n]=(origin,root if j else end)
        colors[n]=j%2
        leaves.append(n)
        n+=1
    return observe(graph,colors,leaves)[2]

def concrete(m,h):
    a,b,r=-2,-1,2*h
    return {a:(r,),b:(r,),r:()},{a:0,b:1,r:0},(a,b)

def family(m):
    rows=[]
    depths=[]
    for h in range(m):
        g,c,w=concrete(m,h)
        def ask(j):
            color=probe(g,c,w,2*j-1,1,2)
            # With distinct binary sides, three-way merge returns the other value.
            return 1-color
        row=tuple(ask(j) for j in range(1,m+1))
        assert row==tuple(int(h<j) for j in range(1,m+1))
        rows.append(row)
        lo,hi,depth=0,m,0
        while hi-lo>1:
            j=(lo+hi)//2
            if ask(j): hi=j
            else: lo=j
            depth+=1
        assert lo==h
        depths.append(depth)
    assert max(depths)==(m-1).bit_length()
    forced={i for r,s in zip(rows,rows[1:]) for i,(x,y) in enumerate(zip(r,s)) if x!=y}
    assert len(forced)==m-1
    return m,len(forced),max(depths)

def dense():
    # Relabel hidden ancestors while preserving visible IDs, vary colors.
    cases=[]
    for z in [0,2,4]:
        for body in [0,1]:
            for extra in [False,True]:
                g={-2:(z,),-1:(z,),z:()}
                if extra: g.update({-2:(9,),9:(z,)})
                c={k:body for k in g}
                c.update({-2:0,-1:1})
                cases.append((g,c))
    probes=0
    for (g,c),(h,d) in combinations(cases,2):
        for n in range(2,6):
            for w in product([-2,-1],repeat=n):
                x,y=observe(g,c,w),observe(h,d,w)
                if x==y:
                    for v in [1,3,5]:
                        for fee in [x[0]-1,x[0],x[0]+1]:
                            if fee>=0:
                                assert probe(g,c,w,v,1,fee)==probe(h,d,w,v,1,fee)
                                probes+=1
                    continue
                if x[2]!=y[2]: continue
                v=Q(x[1]+y[1],2) if x[0]==y[0] else 7
                fee=min(x[0],y[0])
                assert probe(g,c,w,v,1-x[2],fee)!=probe(h,d,w,v,1-x[2],fee)
                probes+=1
    return probes

def monotone():
    ans=[]
    for r in [-1,1]:
        g={0:(r,),2:(r,),r:(),3:(0,),4:(3,),5:(4,2)}
        c={0:0,2:1,r:1,3:0,4:0,5:1}
        for n in range(2,7):
            for w in product([0,2],repeat=n):
                score,_,color=observe(g,c,w)
                assert (score,color)==((n,1) if len(set(w))==2 else (0,c[w[0]]))
        ans.append(observe(g,c,[0,5]))
    assert [r[2] for r in ans]==[1,0]
    return ans

if __name__=='__main__':
    print('size, fixed, adaptive',list(map(family,range(1,33))))
    print('paired probes',dense())
    print('monotone fresh',monotone())
