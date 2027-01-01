from forest import round_plan
from collections import Counter
import random,itertools
from fractions import Fraction as F
rng=random.Random(16007)
counts=Counter()
work=Counter()
def run(n,E,tag='',tiny=True):
    def score(S):
        return sum(E[i][3] for i in S)
    def check(v,coef,sign,parent,depth,order):
        k=order.index(v)
        val=0
        for z in itertools.product([-1,1],repeat=n-k):
            trial=sign.copy()
            prob=1
            for y,s in zip(order[k:],z):
                trial[y]=s
                if y!=v:
                    prob*=6 if y==parent[y] else (5 if s==trial[parent[y]] else 7)
            value=sum(p for a,b,w,p in E if trial[a]>0>trial[b])
            val+=value*prob*trial[v]
            counts['slow']+=1
        assert (val>0)-(val<0)==(coef>0)-(coef<0)
        # E[value|+] - E[value|-] = coefficient / 2 before scaling.
        assert 2*val*6**(2*max(depth))==coef*6**depth[v]*12**(n-k-1)
        counts['decisions']+=1
    marked,cut,classes,base,cost=round_plan(n,E,check if tiny else None)
    work.update(cost)
    m=len(E)
    all_edges=set(range(m))
    def load(S,union):
        counts['schedules']+=1
        d=[0]*(n+1)
        w=[0]*(n+1)
        for i in S:
            a,b,s,p=E[i]
            d[a]+=1
            d[b+union]-=1
            w[a]+=s
            w[b+union]-=s
        return max(itertools.accumulate(d)),max(itertools.accumulate(w))
    K,C=load(all_edges,0)
    def ok(S):
        k,c=load(S,1)
        return k<=K and c<=C
    assert all(ok(S) for S in [cut,base,*classes])
    B=score(all_edges)
    A=score(marked)
    X=score(cut)
    Y=max(map(score,classes))
    U=score(base)
    assert 144*X>=42*A+35*(B-A)
    assert 3*Y>=B-A and 4*U>=B
    assert 55*max(X,Y)>=14*B
    assert set.union(*classes)==all_edges-marked
    counts['cut_wins']+=int(X>U)
    counts['pair_wins']+=int(Y>max(X,U))
    counts['base_wins']+=int(U>max(X,Y))
    counts['cases']+=1
    optimum='skipped'
    if tiny:
        optimum=0
        for mask in range(1<<m):
            S=[i for i in range(m) if mask>>i&1]
            if ok(S): optimum=max(optimum,score(S))
        assert optimum>=max(X,Y,U)
        assert 55*optimum>=14*B
        counts['tight_optimum']+=int(optimum==max(X,Y,U))
    if tag:
        print(tag,'n,m',n,m,'caps',K,C,'B',B,'marked',A,'independent',U,'biased',X,'pairs',Y,'opt',optimum,'cost',dict(cost))
    return optimum
# Symbolic identity q=1/(4sqrt(3)-3) from 3t^2+6t-1=0.
t=F(1,6)
assert (1+t)/(4+3*t+3*t*t)==F(14,55)
assert run(5,[(0,1,14,1),(1,3,8,1),(1,2,12,1),(2,3,11,1),(3,4,14,1)],'c5')==2
run(3,[(0,1,0,0),(0,1,0,2),(1,2,0,4),(1,2,0,1)],'parallel')
run(6,[(0,1,1,1),(0,2,1,1),(1,2,1,1)]+[(i,i+3,2,0) for i in range(3)],'triangle')
run(6,[(i,i+1,3,1) for i in range(5)],'path')
run(6,[(0,i,3,1) for i in range(1,6)]+[(1,2,1,1),(1,4,1,1),(2,5,1,1)],'star')
for vals in itertools.product([-1,0,1],repeat=6):
    run(4,[(i,j,w,1) for (i,j),w in zip(itertools.combinations(range(4),2),vals) if w>=0])
for _ in range(700):
    n=rng.randrange(2,8)
    E=[(*sorted(rng.sample(range(n),2)),rng.randrange(6),rng.randrange(16)) for i in range(rng.randrange(1,11))]
    run(n,E)
for n in [64,128,256,512]:
    E=[(i,i+1,3,1) for i in range(n-1)]+[(i,n-1-i,1,2) for i in range(n//2)]
    run(n,E,'deep',False)
print('counts',dict(counts))
print('work',dict(work))
assert counts['schedules']+counts['slow']<=1000000 and counts['cases']<=10000

