from pins import *
from collections import Counter
import random
rng=random.Random(4401)
work=Work(max_subproblems=5000,max_visits=4000000)
budget=Budget()
c=Counter()
def score(seq,t):
    c['cells']+=len(seq)*len(t)
    assert c['cells']<=4000000
    r=list(range(len(t)+1))
    for a in seq:
        w=[r[0]+1]
        for i,b in enumerate(t):
            w.append(min(w[-1]+1,r[i+1]+1,r[i]+2*(a!=b)))
        r=w
    return r[-1]
def word(k):
    return [rng.randrange(2) for _ in range(rng.randrange(k+1))]
for i in range(196):
    n=i%7+2
    paths={0:[]}
    if i%2: paths[1]=[]
    targets={p:word(7) for p in paths}
    for j in range(n):
        paths[j%len(paths)].append((1<<j,[word(3),word(3)]))
    rules=[]
    for j in range(rng.randrange(1,n*2+1)):
        a,b,*tail=rng.sample(range(1,n+1),min(n,rng.choice([2,3])))
        rules.append(tuple([-a,b]+[x*rng.choice([-1,1]) for x in tail]))
    G,L,F,H,U,k=solve(n,rules,paths,targets,work,budget)
    legal={}
    for v in range(1<<n):
        c['masks']+=1
        assert c['masks']<=50000
        if all(any(bool(v&(1<<(abs(x)-1)))==(x>0) for x in rule) for rule in rules):
            legal[v]=sum(score([a for bit,words in q for a in words[bool(bit&v)]],targets[p]) for p,q in paths.items())
    opt=min(legal.values())
    assert G<=L<=F<=H<=opt<=U==legal[k]
    c.update(dict(proved=int(H==U),miss=int(U>opt),strict=int(H<opt),improved=int(H>L),reach=int(F>L),initial=int(L==U),ternary_gap=int(L>G)))
print(c,work,budget)
