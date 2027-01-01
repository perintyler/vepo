from vector387 import *
from interpolate389 import program
def earlier():
    raw=(Path(__file__).parent.parent/'overlap388'/'main.log').read_bytes()
    assert sha256(raw).hexdigest()=='d9406d71afeed6b37e95ef4d36261fce3974af72fb4e5bdf3a513914aacb3675'
    return {int(k):int(n)for _,k,n in [r.split()for r in raw.splitlines()if r.startswith(b'bin ')]}
def hist(M,H,u,v):
    bins=[Counter(),Counter()]
    for S,n in M.items():
        if (u in S)!=(v in S):continue
        mask=sum(1<<j for j,t in enumerate(H)if (abs(t)in S)!=(t>0))
        bins[u in S][mask]+=n
    Z=Counter()
    for a,n in bins[0].items():
        for b,m in bins[1].items():Z[(a&b).bit_count()]+=2*n*m
    return Z
def run():
    V,C,rep,R,L=data()
    u,v=1024,952
    G,H,K=program(R,u,v,Work())
    H=sorted(H)
    Q={u,v,EARLY,LATE}|set(map(abs,H))
    M=project(set(L),R,Q,learned(rep),Work())
    if M is None:return
    A=Counter({S:n for S,n in M.items()if (EARLY in S)==(LATE in S)})
    B=M-A;P=earlier()
    for i,X in enumerate([A,B,M]):
        N=sum(X.values())**2
        if i<2:assert sum(X.values())==sum(expected()[i].values())
        Z=hist(X,H,u,v);p=sum(Z.values());q=p-Z[0]
        print('population',i,len(X),p/N,q/N,q/p,sorted((k,n/N)for k,n in Z.items()))
        if i==2:
            assert N==sum(P.values())and p==sum(n for k,n in P.items()if k&1)
            print('global direct',(P[0]+max(P[1]-q,0))/N,(N-q)/N)
        for k,n in sorted(Z.items()):print('mass',i,k,n)
if __name__=='__main__':run()
