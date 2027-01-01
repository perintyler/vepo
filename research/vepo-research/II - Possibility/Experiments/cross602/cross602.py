from pack601 import *
from verify598 import zero
from itertools import combinations

def relations(dag,Q,w):
    @cache
    def sub(u,i,bit):
        w.charge('subst',1,200000)
        if not dag.supports[u]>>i&1:return u
        j,l,h=dag.nodes[u]
        if j==i+1:return h if bit else l
        return dag.make(j,sub(l,i,bit),sub(h,i,bit))
    M=defaultdict(list)
    for u,a in Q.items():
        for pair in combinations(sorted(bits(dag.supports[u])),2):
            M[pair].append((u,a))
    G=[set() for _ in range(dag.n)]
    A=[set() for _ in range(dag.n)]
    pairs=[]
    for (i,j),L in sorted(M.items()):
        w.charge('incidences',len(L))
        G[i].add(j)
        G[j].add(i)
        H=Counter()
        for u,a in L:
            for x in [0,1]:
                for y in [0,1]:
                    z=sub(sub(u,i,x),j,y)
                    H[z]+=a if x==y else -a
        v=empty(dag,H)
        if v:pairs.append((i,j))
        if v or not zero(dag,H,w):
            A[i].add(j)
            A[j].add(i)
    sub.cache_clear()
    return pairs,G,A
def empty(dag,H):
    ans=0
    for u,a in H.items():
        while u>=2:u=dag.nodes[u][1]
        ans+=a*u
    return ans
def graph(pairs,G,w):
    E=pairs+[(j,i) for i,j in pairs]
    X=[0]*len(G)
    Y=[0]*len(G)
    for k,(i,j) in enumerate(E):
        X[i]|=1<<k
        Y[j]|=1<<k
    Z=[]
    for i,j in E:
        w.charge('clash',len(G[i])+len(G[j]))
        q=X[i]|Y[i]|X[j]|Y[j]
        for k in G[i]:q|=Y[k]
        for k in G[j]:q|=X[k]
        Z.append(q)
    return E,X,Y,Z
def greedy(g,mask,w):
    E,X,Y,Z=g
    M=[]
    while mask:
        w.charge('rank',mask.bit_count())
        t=min(bits(mask),key=lambda k:(Z[k]&mask).bit_count())
        M.append(E[t])
        mask&=~Z[t]
    return M
def ordered(g,O,w):
    E,X,Y,Z=g
    outgoing=0
    incoming=(1<<len(E))-1
    choices=[]
    for i in O:
        outgoing|=X[i]
        incoming&=~Y[i]
        choices.append(greedy(g,outgoing&incoming,w))
    return choices

def inspect(dag,Q,D):
    w=Work()
    E,G,A=relations(dag,Q,w)
    print('pairs',len(E),sum(map(len,G))//2,sum(map(len,A))//2,len(dag.nodes),dict(w))
    L=factors(dag,Q)
    source=sorted({i for S,F in L for i in bits(S)})
    nested=[i for S,F in L for i in separator(dag,F,S,w)]
    for tag,R in [('scope',G),('actual',A)]:
        g=graph(E,R,w)
        free=greedy(g,(1<<len(g[0]))-1,w)
        def show(name,M,k):
            assert len({i for e in M for i in e})==2*len(M)
            assert all(i not in R[y] for i,j in M for x,y in M if y!=j)
            print(tag,name,k,len(M),[(D[i],D[j]) for i,j in M])
        show('free',free,-1)
        for name,O in [('source',source),('nest',nested)]:
            choices=ordered(g,O,w)
            k=max(range(len(O)),key=lambda k:len(choices[k]))
            show(name,choices[k],D[O[k]])
    print(dict(w))
if __name__=='__main__':
    p,D,dag,b,Q,ix=read()
    inspect(dag,Q,D)
