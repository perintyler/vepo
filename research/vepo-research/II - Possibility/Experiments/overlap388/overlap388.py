from proof384 import targets,Work,Counter,Path
from routing_domains import signatures
from hashlib import sha256
from math import prod
def masses():
    raw=(Path(__file__).parent.parent/'vector387'/'main.log').read_bytes()
    assert sha256(raw).hexdigest()=='906e8f82e361d01401ff609e865f6e2f09d58cd63d5dae744318e56e60acd73d'
    M={int(k):int(n) for tag,k,n in (r.split()for r in raw.splitlines()if r.startswith(b'm '))}
    assert len(M)==7680
    return M
def joint(M,U,complement,w):
    T=Counter()
    w.charge('project',len(M))
    for k,n in M.items():T[k&U]+=n
    w.charge('mul',len(T))
    return sum(n*T[k^U if complement else k]for k,n in T.items())
def invert(M,H,w):
    N=sum(M.values())**2
    memo={};z=[]
    for b in range(1<<len(H)):
        U=0
        for j,h in enumerate(H):
            if b>>j&1:U|=h
        if U not in memo:memo[U]=joint(M,U,True,w)
        z.append(memo[U])
    p=z[:]
    for j in range(len(H)):
        for b in range(len(p)):
            if not b>>j&1:
                p[b]-=p[b|1<<j]
                w.charge('sub',1)
    assert min(p)>=0 and sum(p)==N
    assert all(z[b]==sum(n for k,n in enumerate(p)if k&b==b)for b in range(len(p)))
    return p,z,len(memo)
def run():
    M=masses();w=Work();N=sum(M.values())**2
    B=targets();Q=sorted(set().union(*B))
    def mask(S):return sum(1<<Q.index(i)for i in S)
    H=list(map(mask,B))
    p,z,t=invert(M,H,w)
    print('invert',len(H),t,sum(n>0 for n in p),w)
    print('certified',p[0]/N)
    f=[z[1<<j]/N for j in range(len(H))]
    print('marginals',f,'singletons',[p[1<<j]/N for j in range(len(H))])
    print('event_independence',prod(1-a for a in f))
    singles=[joint(M,1<<i,True,w)/N for i in range(len(Q))]
    print('bit_independence',prod(1-prod(singles[Q.index(i)]for i in h)for h in B))
    S=signatures(B,w)
    scores={s:joint(M,mask(s),False,w)for s in S}
    assert max(scores.values())<=p[0]
    for k in sorted(set(map(len,S))):
        a=max((scores[s],sorted(s))for s in S if len(s)==k)
        print("best",k,a[1],a[0]/N,(p[0]-a[0])/N)
    print('first',scores[frozenset([952,1616,1649,1787])]/N)
    print('total',w)
    for b,n in enumerate(p):print("bin",b,n)
if __name__=='__main__':run()
