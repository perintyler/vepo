from itertools import combinations
from collections import Counter
def construct(n,q,stats):
    todo=list(combinations(range(n),3))
    masks=[0]
    groups=[]
    while todo:
        w=[Counter() for _ in range(n)]
        for a,b,c in todo:
            w[b][a]+=1
            w[c][a]+=1
            w[c][b]+=1
        lab=[]
        buckets=[0]*q
        for x in range(n):
            load=[0]*q
            for p,v in w[x].items():
                load[lab[p]]+=v
            stats['pair-adds']+=len(w[x])
            g=load.index(min(load))
            lab.append(g)
            buckets[g]|=1<<x
        rem=[s for s in todo if len({lab[x] for x in s})<3]
        stats['triples']+=len(todo)
        assert len(rem)*q<=len(todo)*3
        todo=rem
        groups.append(lab)
        masks.extend(buckets)
        masks.extend(((1<<n)-1)^b for b in buckets)
    return masks,groups
def audit(n,M,stats):
    L=(n-1).bit_length()
    q=min(n,M//(16*L))
    assert q>=6
    ms,groups=construct(n,q,stats)
    assert len(ms)<=M
    flips=sum((x^y).bit_count() for x,y in zip(ms,ms[1:]+[0]))
    stats.update(configurations=len(ms),changes=flips)
    assert flips<=6*n*len(groups)
    assert len(groups)<=3*L
    freq=[0]*n
    for x,y in zip(ms,ms[1:]+[0]):
        for i in range(n):freq[i]+=(x^y)>>i&1
    assert max(freq)<=6*len(groups)
    for tri in combinations(range(n),3):
        stats['audit']+=1
        m=sum(1<<x for x in tri)
        r={s&m for s in ms}
        assert {0,*(1<<x for x in tri),*(m^(1<<x) for x in tri)}<=r
    print(n,M,q,len(groups),len(ms),len(set(ms)),flips,flush=True)
stats=Counter()
for n in [12,24,48,72]:
    for q in sorted({6,9,12,24,n}):
        if q<=n:audit(n,16*q*(n-1).bit_length(),stats)
print(stats)
assert stats['configurations']<=500000 and stats['changes']<=3000000 and stats['audit']+stats['triples']<5000000
