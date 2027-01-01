from interleaving import Chains
from itertools import product
from collections import Counter
from math import factorial
from random import Random
rng=Random(277)
groups=[(2,3),(3,2)]
reserve=0
for m,l in groups:
    size=factorial(m*l)//factorial(l)**m
    reserve+=m**(m*l)+(7-m)*size*4*(1+size+(l+1)**m)
reserve+=12*2*4*626
print('reserved',reserve)
assert reserve<=500000
count=0
def tick(n=1):
    global count
    assert count+n<=reserve
    count+=n
def named(chains,seq):
    p=[0]*len(chains)
    out=[]
    for i in seq:
        out.append(chains[i][p[i]])
        p[i]+=1
    return tuple(out)
def panel(chains,seq,w,q,longest):
    model=Chains(chains,w)
    word=named(chains,seq)
    first=model.sample(q,seed)
    def explain(cut):
        tick()
        chosen={x for c,n in zip(chains,cut) for x in c[:n]}
        for d in range(w,0,-1) if longest else [1]:
            for x,y in zip(word,word[d:]):
                if x not in chosen and y in chosen:return x,y
        return None
    rec=model.recover(first,lambda batch:tuple(map(explain,batch)))
    assert rec.word==word
    return rec

for m,l in groups:
    chains=tuple(tuple(f'{i}.{j}' for j in range(l)) for i in range(m))
    words=[]
    for z in product(range(m),repeat=m*l):
        tick()
        if any(z.count(i)!=l for i in range(m)):continue
        p=[0]*m;rows=[]
        for i in z:
            p[i]+=1;rows.append(tuple(p))
        words.append((z,rows[:-1],named(chains,z)))
    for w in range(m,7):
        legal=[(z,P,W) for z,P,W in words if all(len(set(z[j:j+w]))==m for j in range(len(z)+1-w))]
        hits=0
        full=(l+1)**m-2
        for j,(z,_,_) in enumerate(legal):
            for q in (0,full//5,full//2,full):
                tick()
                seed=rng.randrange(1<<31)
                rec=panel(chains,z,w,q,bool(j%2))
                support=Counter()
                total=0
                for _,P,W in legal:
                    tick()
                    if all(p in P if pair is None else 0<W.index(pair[1])-W.index(pair[0])<=w
                           for p,pair in rec.evidence[:q]):
                        total+=1
                        support.update(P)
                assert total==rec.pool.words and support==rec.pool.support
                assert set(support)-set(p for p,_ in rec.evidence[:q])==set(rec.pool.missing)
                hits+=1
        print('small',m,l,w,len(legal),hits)

m=l=4
chains=tuple(tuple(f'{i}.{j}' for j in range(l)) for i in range(m))
records={}
for j in range(12):
    z=sum((rng.sample(range(m),m) for _ in range(l)),[])
    seed=rng.randrange(1<<31)
    for long,q in product([False,True],[12,48,120,250]):
        tick()
        r=records.setdefault((long,q),[])
        try:
            rec=panel(chains,z,7,q,long)
        except ValueError as err:
            if '60000' not in str(err):raise
            continue
        r.append(sum(rec.sizes))
for k,r in records.items():
    print('large',k,len(r),[min(r),sum(r),max(r)] if r else None)
print('count',count)
