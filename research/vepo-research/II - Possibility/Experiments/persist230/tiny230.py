from persist230 import *

def check(g,s,A):
    d=len(s)
    F=g.universe
    M={letter(g,F,1,r):j for j,r in enumerate(A)}
    B=orbit(M,w,'orbit')
    I=[x for x in range(1<<d)if all(not g.pred[b]&~x for b in bits(x))]
    def solve(S):
        D=dict.fromkeys(S,0)
        for r in A:
            w.charge('dp',len(S)**2)
            D={y:sum(r[i]for i in range(d)if y>>i&1)+max(c-changes(s,x,y) for x,c in D.items()) for y in S}
        return max(D.values())
    v,p=cut(g,s,A,1,Flow())
    assert solve(B)==v==solve(I)
    j=0
    while j<len(A):
        if not p[j]:j+=1;continue
        k=j+1
        while k<len(A)and p[k]:k+=1
        x=0
        run=[letter(g,F,1,r)for r in A[j:k]]
        if j==0:
            for u,z in reversed(run):x=(x|u)&~z
        for i,(u,z) in enumerate(run,j):
            x=(x|u)&~z
            assert x in B
            p[i]=x
        j=k
    assert v==sum(r[i]for x,r in zip(p,A)for i in g.ids if x>>i&1)-sum(changes(s,x,y)for x,y in zip(p,p[1:]))
    return v,p
w=Work()
print('review',check(Groups([0,1,2],[(-2,1),(-3,1)]),[1]*3,[[100,0,0],[100,7,0],[100,-7,0],[100,0,7]]))
rng=Random(230)
for it in range(63):
    d=rng.randrange(2,7)
    s=[rng.randrange(1,4)for _ in range(d)]
    g=Groups(list(range(d)),[(-j-1,i+1)for j in range(1,d)for i in range(j)if i==0 or rng.randrange(4)==0])
    A=[[rng.randrange(-120,60)]+[rng.choice([0,0,40]+([-40]if not g.succ[1<<i]else [])) for i in range(1,d)]for _ in range(rng.randrange(1,9))]
    check(g,s,A)
print('tiny',64,w)
