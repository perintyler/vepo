from split import optimize_linked
from frame import frame_binary
from itertools import product
from collections import Counter
from random import Random

def trial(plan,h,t,weight,key):
    ro=frame_binary([g if len(g)==1 else g[1:] for g in plan],h,token_cost=weight.get)
    price=lambda w:sum(weight[x] for x in w)
    k=sum(len(g)>1 for g in plan)
    known=sum(price(w) for g in plan for w in (g if len(g)==1 else g[1:]))+k*t
    score=sum(sum(price(w) for w in g)+(t if len(g)==2 else h) for g in ro)
    C['all']+=1
    if score-known<=t:
        C['simple']+=1
        return
    work=Counter()
    try:
        opt=optimize_linked(plan,h,extra=t-h,token_cost=weight.get,strategy='complement',work=work,max_states=10000)
    except OverflowError:
        C['over']+=1
        return
    C['tests']+=1
    assert C['tests']<=50000
    if work['cost']<score:
        print('counter',key,plan,ro,score,opt,work,h,t,weight,flush=True)
        raise SystemExit

C=Counter()
rng=Random(770)
arms=[('','a'),('','b'),('','ab'),('a','b'),('aa','b'),('aa','bb'),('a','bb')]
literals=['','a','b','ab','ba','aa','bb']
for k in [1,2]:
    for g in product(arms,repeat=k):
        for fillers in product(literals[:5],repeat=k+1):
            P=[]
            for i,pair in enumerate(g):
                P.extend([(fillers[i],),(i,*pair)])
            P.append((fillers[-1],))
            trial(P,1,1,dict(a=1,b=1),'tiny')
print(C,flush=True)
for j in range(6000):
    k=rng.randint(1,4)
    P=[]
    for i in range(k):
        P.extend([(rng.choice(literals),),(i,*rng.choice(arms))])
    P.append((rng.choice(literals),))
    h=rng.randint(1,4)
    trial(P,h,h,dict(a=rng.randint(1,6),b=rng.randint(1,6)),j)
print(C)
