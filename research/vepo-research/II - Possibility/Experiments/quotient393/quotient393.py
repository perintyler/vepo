from overlap388 import masses,targets,signatures,Work,Counter
def coordinates(M,B,w):
    Q=sorted(set().union(*B))
    def mask(A):return sum(1<<Q.index(i)for i in A)
    H=list(map(mask,B))
    T=list(map(mask,signatures(B,w)))
    return H,T,Q
def graph(M,H,w):
    full=(1<<len(M))-1
    N=[full]*len(M)
    assert len(M)<100000
    for h in H:
        bins=Counter()
        for i,x in enumerate(M):bins[x&h]|=1<<i
        for i,x in enumerate(M):N[i]&=~bins[~x&h]
        w.charge("bins",2*len(M))
    return N
def run():
    M=sorted(masses());B=targets()
    w=Work();H,T,Q=coordinates(M,B,w)
    N=graph(M,H,w)
    print("vertices",len(M),"adjacency",sum(a.bit_count()for a in N),"distinct",len(set(N)))
    full=(1<<len(M))-1
    hub=[i for i,t in enumerate(N)if t==full]
    print("hubs",len(hub),[M[i]for i in hub[:10]])
    print("degree",min(t.bit_count()for t in N),max(t.bit_count()for t in N))
    choices=[]
    for t in T:
        w.charge('projections',len(M))
        choices.append((len({i&t for i in M}),t))
    k,t=min(choices)
    print('cliques',k,[v for i,v in enumerate(Q)if t>>i&1],Counter(n for n,t in choices))
    print(w)
if __name__=='__main__':run()
