from pre559 import *
from preference_cores import discover
from collections import defaultdict
def groups(p,r,z,c,N):
    T=[];W=[];J=[]
    for i,(_,_,u,g,b,v) in enumerate(p.chunks):
        if not c[i]:continue
        T.append(soft(u,g,r.target[i]^bool(z>>i&1)^(c[i]<0)))
        W.append(abs(c[i]));J.append(i)
    w=Work()
    G=discover(p.clauses,T,list(range(len(T))),w)
    print('disjoint',len(G),(sum(-v for v in c if v<0)-sum(min(W[j] for j in g) for g in G))/N)
    G,V,n,loss=refine(p.clauses,T,W,Work())
    print('refine',len(G),n,(sum(-v for v in c if v<0)-V)/N)
    print('overlap',len(set(i for g in G for i in g)),sum(map(len,G)))
    print('rows',[[J[i] for i in g] for g in G])
    return [[J[i] for i in g] for g in G]

def moves(p,r,z,c,d,w):
    x=r.model(z,w)
    rows=defaultdict(list)
    terms=defaultdict(list)
    for C in p.clauses:
        for i in C:rows[abs(i)].append(C)
    for i,(_,_,u,g,b,v) in enumerate(p.chunks):
        for j in {abs(u),abs(g)}:terms[j].append(i)
    a=x|{TRUE:True}
    def label(i):
        u,g=p.chunks[i][2:4]
        return all(a[abs(j)]==(j>0) for j in (u,g))
    for j in x:
        w.charge('rows',sum(map(len,rows[j])))
        a[j]=not a[j]
        if all(satisfies(C,a) for C in rows[j]):
            J=[i for i in terms[j] if label(i)!=(r.target[i]^bool(z>>i&1))]
            h=sum(d[i] for i in J)
            v=sum(c[i] for i in J)
            assert v>=0
            if 0<h<=820:yield j,h,v
        a[j]=not a[j]

def pilot(p,r,z,c,d,N):
    w=Work()
    M=list(moves(p,r,z,c,d,w))
    print('moves',len(M),dict(w))
    x=r.model(z,w)
    table={0:(0,())}
    for j,h,v in M:
        w.charge('transitions',len(table))
        for b,(u,t) in list(table.items()):
            if h+b<=820 and (h+b not in table or table[h+b][0]>u+v):
                table[h+b]=(u+v,t+(j,))
    print('cells',len(table),dict(w))
    if 820 in table:
        value,path=table[820]
        a=x|{j:not x[j] for j in path}
        wrong=[C for C in p.clauses if not satisfies(C,a)]
        print('candidate',value/N,path,'wrong',len(wrong),wrong[:3])
        y=sum(1<<i for i,v in enumerate(labels(p.chunks,a)) if v!=r.target[i])
        print('actual',sum(d[j] for j in bits(y^z)),sum(c[j] for j in bits(y^z))/N)
        return a,y

if __name__=='__main__':
    p,r,z,N,dual,c,d=init()
    pilot(p,r,z,c,d,N)
    groups(p,r,z,c,N)
