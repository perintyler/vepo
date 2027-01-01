from random import Random
from itertools import product
rng=Random(558)
checked=0
for trial in range(300):
    n=rng.randrange(2,8)
    X=list(range(1<<n))
    A,B=rng.sample(X,2)
    D=[rng.randrange(1,8) for _ in range(n)]
    def dist(x,y):return sum(d for j,d in enumerate(D) if (x^y)>>j&1)
    U={x:rng.randrange(-20,21) for x in X}
    for h,k in product(range(5),repeat=2):
        M={x:U[x]+max(h-k,0)*dist(x,A)+max(k-h,0)*dist(x,B) for x in X}
        W={x:U[x]+h*dist(x,A)+k*dist(x,B) for x in X}
        v=min(M.values())
        tight={x for x in X if M[x]==v and (min(h,k)==0 or dist(x,A)+dist(x,B)==dist(A,B))}
        assert min(W.values())>=v+min(h,k)*dist(A,B)
        assert bool(tight)==(min(W.values())==v+min(h,k)*dist(A,B))
        if tight:assert tight=={x for x in X if W[x]==min(W.values())}
        checked+=1
family=['000','110','010','011']
def score(p,q):
    costs=[u+p*x.count('1')+q*sum(c!=d for c,d in zip(x,'110')) for x,u in zip(family,[0,0,-1,-3])]
    return [family[i] for i,u in enumerate(costs) if u==min(costs)]
assert score(2,2)==['010']
assert all('010' not in score(0,j)+score(j,0) for j in range(10))
print(checked)
