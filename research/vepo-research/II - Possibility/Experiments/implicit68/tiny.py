from local import *
from itertools import product
from random import Random
r=Random(6801)
w=Counter()
for i in range(100):
    n=r.randint(2,5)
    K=r.randint(0,6)
    owner={1<<j:j for j in range(n)}
    rules=[]
    for _ in range(r.randint(0,4)):
        c=r.sample(range(1,n+1),r.randint(2,min(n,3)))
        c[0]*=-1
        rules.append(tuple(c))
    terms={1<<j:r.randint(-3,4) for j in range(n)}
    entries={}
    for x in range(1<<n):
        if all(any(bool(x&idx(abs(v)))==(v>0) for v in c) for c in rules):
            entries[x]=sum(v for m,v in terms.items() if x&m)
    rep,dag,members,small=reduce(n,rules,Counter())
    compact=Counter()
    for mask,c in terms.items(): compact[idx(rep[mask.bit_length()])]+=c
    seq,meta=order(members,list(map(scope,small))+list(compact))
    low,data,_,_,_=observations(members,small,compact,rules)
    assert low==min(entries.values())
    ref=min(entries,key=entries.get)
    roots,frozen,lab=build((members,small,compact,seq),owner,rules,low,data,ref,K,Counter())
    counts,front=solve(roots,K,Counter())
    near={x:v-low for x,v in entries.items() if v<=low+K}
    assert Counter(near.values())==counts
    e,(v,caps)=max(front.items(),key=lambda t:t[1][0])
    chosen=[unpack(roots,frozen,caps,j) for j in range(v)]
    assert len(dict(chosen))==v and all(near[x]==d for x,d in chosen)
    menus=[]
    for p in roots:
        m=sum(b for b,t in owner.items() if lab[t]==p)
        states=sorted({x&m for x in near})
        menus.append(states)
    if math.prod((1<<len(ms))-1 for ms in menus)>1200:
        w['skipped_large']+=1
        continue
    w['brute']+=1
    best=0
    for selections in product(*(range(1,1<<len(ms)) for ms in menus)):
        w['subsets']+=1
        options=[[x for k,x in enumerate(ms) if s>>k&1] for s,ms in zip(selections,menus)]
        good=True
        for values in product(*options):
            w['probes']+=1
            if sum(values) not in near: good=False;break
        if good: best=max(best,math.prod(map(len,options)))
        assert w['subsets']<=200000 and w['probes']<=10**6
    assert best==v
print(w)
