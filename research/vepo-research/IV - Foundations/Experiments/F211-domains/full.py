from itertools import permutations
from functools import cache
ops=0
def step():
    global ops
    assert ops<400000
    ops+=1
for n in range(3,7):
    N=n*n
    W=[sum(1<<(n*i+j) for i,j in enumerate(p)) for p in permutations(range(n))]
    FULL=(1<<len(W))-1
    T=[sum(1<<i for i,p in enumerate(W) if p>>j&1) for j in range(N)]
    @cache
    def game(S):
        step()
        if S.bit_count()==1:return 0,0,0,0
        branches={(S&t,S&~t) for t in T}-{(S,0),(0,S)}
        v=[(game(y),game(z)) for y,z in branches]
        return (min(1+z[0] for y,z in v),
                max(min(1+z[0] for y,z in v),max(y[1] for y,z in v)),
                min(max(y[2],1+z[2]) for y,z in v),max(min(1+z[0] for y,z in v),max(max(y[3],z[3]) for y,z in v)))
    def obtain(G):
        return sum(1<<i for i,p in enumerate(W) if not p&~G)
    def full(F):
        step()
        answers={}
        for i,w in enumerate(W):
            M=F&w
            answers[M]=answers.get(M,0)|(1<<i)
        C=F.bit_count()+n
        return tuple(C+max(game(S)[k]-M.bit_count() for M,S in answers.items()) for k in range(4))
    if n>=4:
        G=sum(1<<(n*i+j) for i in range(n) for j in range(i,n)) | (1<<(n*n-n))
        print('wrap',n,game(obtain(G)),full(((1<<N)-1)^G),ops,flush=True)
    if n>=5:
        G=30210423 if n==5 else 62182707421
        S=obtain(G)
        print('witness',n,G,S.bit_count(),game(S),full(((1<<N)-1)^G),ops,flush=True)
        branch=[]
        for i,t in enumerate(T):
            if S&t and S&~t:branch.append((i,game(S&t),game(S&~t)))
        print('branches',branch,flush=True)
    if n>4:continue
    data={}
    bad=[0]*4
    for F in range(1<<N):
        f=full(F)
        rows=tuple(sorted(sum((F>>(i*n+j))&1 for j in range(n)) for i in range(n)))
        cols=tuple(sorted(sum((F>>(i*n+j))&1 for i in range(n)) for j in range(n)))
        box=data.setdefault((rows,cols),{})
        box[f[2]]=F
        for i in range(4):bad[i]+=int(f[i]!=f[2])
    print('masks',n,bad,ops)
    print('equal marginals',next(((k,v) for k,v in data.items() if len(v)>1),None))
    print('same degrees',next(((k,v) for k,v in data.items() if len(v)>1 and len(set(k[0]+k[1]))==1),None))
