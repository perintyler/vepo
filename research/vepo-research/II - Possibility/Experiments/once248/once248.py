from pair247 import *
def scc(G):
    R={v:[]for v in G}
    for v,adj in G.items():
        for x in adj:R[x].append(v)
    order=[]
    seen=set()
    for v in G:
        if v in seen:continue
        stack=[(v,False)]
        while stack:
            x,end=stack.pop()
            if end:order.append(x);continue
            if x in seen:continue
            seen.add(x)
            stack.append((x,True))
            stack.extend((y,False)for y in G[x]if y not in seen)
    parts=[]
    while order:
        x=order.pop()
        if x not in seen:continue
        todo=[x];seen.remove(x)
        comp=[]
        while todo:
            x=todo.pop()
            comp.append(x)
            for y in R[x]:
                if y in seen:
                    seen.remove(y)
                    todo.append(y)
        parts.append(sorted(comp))
    return parts

def route(X,Y,A):
    G={i:[j for j,T in row.items()if not T[X[i]]>>Y[j]&1]
       for i,row in enumerate(A)if X[i]!=Y[i]}
    return scc(G)

def envelope(S,U,A,w):
    G={(i,a,b):[]for i,m in enumerate(S)for a in indices(m)for b in indices(U[i])if a!=b}
    w.charge('nodes',len(G),250000)
    for (i,a,b),out in G.items():
        for j,T in A[i].items():
            c,d=S[j]&T[a],U[j]&T[b]&~T[a]
            w.charge('probe',1+c.bit_count()*d.bit_count())
            w.charge('arc',c.bit_count()*d.bit_count(),250000)
            out.extend((j,x,y)for x in indices(c)for y in indices(d))
    return G

def bounds(G):
    return sorted([(len({x[0]for x in comp}),len(comp),sorted({x[0]for x in comp}))for comp in scc(G)],reverse=True)

def size(steps):return max(map(len,steps),default=0)
def one(X,Y,steps):
    x=list(X)
    for group in steps:
        for i in group:x[i]=Y[i]
        yield tuple(x)
    assert tuple(x)==tuple(Y)
if __name__=='__main__':
    donors,_=inputs(sys.argv[1:])
    w=Work()
    paths,D,B,u,uses=generate([d for r,d in donors],w)
    S,A=make(D,B)
    X=[tuple(row.index(row[j])for row in D)for j in range(12)]
    L,R=sorted(partition(S,A,w),key=lambda Q:not inside(X[0],Q))
    raw={i:list(G)for i,G in enumerate(A)}
    print('raw',list(map(len,scc(raw))))
    for P,Q in [(S,S),(L,L),(R,R),(L,R)]:
        G=envelope(P,Q,A,w)
        b=bounds(G)
        print('bound',len(G),sum(map(len,G.values())),[x for x in b if x[0]>1][:8],flush=True)
    n=0
    for i,j in combinations(range(12),2):
        steps=route(X[i],X[j],A)
        for x in one(X[i],X[j],steps):
            assert not violation(x,B)
            if (i,j)in [(0,11),(8,9)]:assert valid(x,u,uses)
            n+=1
        print(i,j,size(steps),len(steps),[q for q in steps if len(q)>1])
    print('total',n,w)
