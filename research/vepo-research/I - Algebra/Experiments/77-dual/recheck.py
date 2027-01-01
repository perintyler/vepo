from binary_normal import normalize_binary
from frame import frame_binary
from split import optimize_linked
from collections import Counter
from random import Random
from itertools import product

def lcs(a,b,w):
    row=[0]*(len(b)+1)
    for x in a:
        out=[0]
        for j,y in enumerate(b):
            out.append(row[j]+w[x] if x==y else max(out[-1],row[j+1]))
        row=out
    return row[-1]

rng=Random(771)
C=Counter()
words=[''.join(w) for d in range(1,4) for w in product('ab',repeat=d)]
for index in range(4000):
    k=rng.randrange(1,4)
    p=[]
    for i in range(k):
        p.extend([(rng.choice(words),),(i,*rng.sample(words,2))])
    p.append((rng.choice(words),))
    w=dict(a=rng.randint(1,8),b=rng.randint(1,8))
    menus=[g if len(g)==1 else g[1:] for g in p]
    norm=normalize_binary(menus)
    overlap=[lcs(*g,w) for g in norm if len(g)==2]
    h=rng.randrange(1,5)
    e=rng.choice([0,max(overlap),rng.randint(0,6)])
    ro=frame_binary(menus,h,token_cost=w.get)
    cost=sum(sum(w[x] for s in g for x in s)+h+e*(len(g)-1) for g in ro)
    trial=Counter()
    try:
        opt=optimize_linked(p,h,extra=e,token_cost=w.get,strategy='both',work=trial,max_states=100000)
    except OverflowError:
        C['over']+=1
        continue
    B=Counter(g[0] for g in opt if len(g)==3)
    names=[i for i in B if B[i]>1]
    # Stronger bound per repeated name, using canonical role transport.
    from branch_map import branch_map
    target=[tuple(g) for g in norm]
    mapping=branch_map(menus).transport(branch_map(target))
    gain=sum(overlap[mapping[i][0]]-e for i in names)-sum(B[i]-2 for i in names)*(h+e)
    assert 0<=cost-trial['cost']<=gain,(p,norm,h,e,names,gain,cost,trial)
    if cost>trial['cost'] and cost-trial['cost']==gain:
        if not C['positive_tight']:print('positive',p,norm,w,h,e,opt,trial['cost'],cost,gain)
        C['positive_tight']+=1
    C.update(done=1,cert=max(overlap)<=e,nonempty=max(overlap)>0,positive_cert=0<max(overlap)<=e,
             improved=cost>trial['cost'],nontrivial=bool(names),tight=bool(names) and cost-trial['cost']==gain)
print(C)
