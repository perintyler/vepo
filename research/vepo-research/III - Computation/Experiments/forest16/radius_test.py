from radius import bounded
from forest import round_plan
from fractions import Fraction as F
import itertools,random
from collections import Counter
log=Counter()
rng=random.Random(16007)
t=F(2,13)
q=(1+t)/(4+3*t+3*t*t)
def delta(L):
    return F(3,2)*(1+t)*t**(L+1)/(1-t)
assert q==F(195,766) and q-F(14,55)==F(1,42130)
assert delta(6)<q-F(14,55)
print('t',t,'q',q,'loss cap',delta(6),'slack',q-F(14,55))
def run(n,E,tag='',slow=False):
    def reward(S):return sum(E[i][3] for i in S)
    def audit(v,coef,sign,parent,depth,order):
        # Direct conditional coefficient using the full ancestral chain.
        def unknown(x):
            h=0
            while x!=v and not sign[x]:
                if x==parent[x]:return False,F(0)
                x=parent[x]
                h+=1
            return (x==v),(-t)**h*(1 if x==v else sign[x])
        info=[unknown(x) for x in range(n)]
        val=0
        for i,j,w,p in E:
            x,u=info[i]
            y,z=info[j]
            if x: val+=p*u
            if y: val-=p*z
            if x!=y: val-=p*u*z
        log['coeff_checks']+=1
        if max(depth)<=6: assert val==F(coef,13**12)
        if val!=F(coef,13**12):log['truncated']+=1
        if (val>=0)!=(coef>=0):log['sign_change']+=1
        return val
    marked,S,A,c=bounded(n,E,audit=audit if slow else None)
    _,R,_,U,_=round_plan(n,E)
    W=reward(range(len(E)))
    M=reward(marked)
    uncut=reward(S)
    p=(M*(1+t)+(W-M)*(1-t*t))/4
    assert uncut>=p-delta(6)*W
    choice=max(uncut,*map(reward,A))
    assert 55*choice>=14*W
    if slow:
        _,T,_,_=bounded(n,E,max(n,6))
        assert reward(T)>=p
        log['different']+=int(S!=T)
        log['worse_truncated']+=int(uncut<reward(T))
        log['better_truncated']+=int(uncut>reward(T))
    # Entire union and relaxed capacities via difference arrays.
    def caps(subset,extra):
        count=[0]*(n+1)
        size=count.copy()
        for e in subset:
            i,j,w,_=E[e]
            count[i]+=1
            count[j+extra]-=1
            size[i]+=w
            size[j+extra]-=w
        return max(itertools.accumulate(count)),max(itertools.accumulate(size))
    K,C=caps(range(len(E)),0)
    for Z in [S,*A]:
        k,m=caps(Z,1)
        assert k<=K and m<=C
    log['n']+=n
    log['m']+=len(E)
    log['cases']+=1
    log['schedules']+=10+4*slow
    log['events']+=c['events']
    log['better_than_base']+=int(choice>reward(U))
    log['worse_than_base']+=int(choice<reward(U))
    log['cross_omitted']+=c['cross_omitted']
    if tag:print(tag,n,len(E),W,choice,reward(R),reward(U),dict(c))
for _ in range(700):
    n=rng.randrange(2,8)
    E=[(*sorted(rng.sample(range(n),2)),rng.randrange(6),rng.randrange(16)) for i in range(rng.randrange(1,11))]
    run(n,E,slow=True)
for n in [64,128,256,512]:
    E=[(i,i+1,3,1) for i in range(n-1)]+[(i,n-1-i,1,2) for i in range(n//2)]
    run(n,E,'deep',n<=128)
# An oriented path whose interior signs have a locally vanishing linear term.
for n in [12,20,28]:
    for trial in range(70):
        order=rng.sample(range(n),n)
        E=[(*sorted([x,y]),n-i+5,rng.randrange(4)) for i,(x,y) in enumerate(zip(order,order[1:]))]
        E.extend([(*sorted(rng.sample(range(n),2)),1,rng.randrange(4)) for _ in range(n)])
        run(n,E,'branches' if trial==0 else '',True)
print(dict(log))
assert log['schedules']<=200000 and log['m']<=100000 and log['cases']<=3000

