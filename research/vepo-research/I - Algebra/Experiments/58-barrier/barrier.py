from collections import Counter
from itertools import product
from random import Random
from functools import lru_cache
from trace_plan import compile_traces

@lru_cache(1500)
def down(w):
    D={''}
    for x in w:
        D |= {v+x for v in D}
    return D

def embeds(w,s):
    it=iter(s)
    return all(t in it for t in w)

def encode(w):
    return ''.join(x+str(2+int(x)) for x in w)

def runs(w):
    return int(bool(w))+sum(a>=b for a,b in zip(w,w[1:]))

def trial(words,c,small):
    h=max(map(len,set.intersection(*map(down,words))))
    encoded=list(map(encode,words))
    if small:
        X=set.intersection(*map(down,encoded))
        for w in X:
            projection=''.join(str(int(x)%2) for i,x in enumerate(w) if i==0 or w[i-1]>=x)
            assert all(embeds(projection,v) for v in words)
            c['projections']+=1
        assert max(map(runs,X))==h
    c['instances']+=1
    for k in range(1,min(map(len,words))+2):
        C='0123'*(k-1)
        marked=[s+'dc' for s in encoded]
        marked[1]='d'+encoded[1]+'c'
        marked.append('d'+C+'c'+encoded[0])
        local=Counter()
        plan=compile_traces(marked,work=local)
        c['cells']+=local['raw']
        c['edges']+=local['raw_edges']
        assert c['cells']<=4000000
        c['tests']+=1
        assert c['tests']<=200000
        c['split']+=len(plan.stages)>1
        assert (len(plan.stages)==2)==(h<k) and len(plan.stages) in (1,2)
        if small:
            Y={w for w in X if embeds(w,C)}
            assert (X==Y)==(h<k)
            D={w for w in down(marked[0]) if all(embeds(w,s) for s in marked[1:])}
            assert D==X|{'d','dc'}|{w+'c' for w in Y}
            assert (D==Y|{'d','dc'}|{w+'c' for w in Y})==(h<k)
            c['marked_words']+=len(D)
            P='01'
            S='23'
            pad=[P+e+S for e in encoded]+[P+C+encoded[0]+S]
            prefix=[P+e for e in encoded]+[P+C]
            full={w for w in down(pad[0]) if all(embeds(w,s) for s in pad[1:])}
            left={w for w in down(prefix[0]) if all(embeds(w,s) for s in prefix[1:])}
            assert (full=={v+s for v in left for s in down(S)})==(h<k)
            c['padding_words']+=len(full)

c=Counter()
for q,n in [(2,4),(3,3)]:
    words=[''.join(t) for i in range(n+1) for t in product('01',repeat=i)]
    for X in product(words,repeat=q):
        trial(X,c,True)
    print(q,c,flush=True)
rng=Random(580)
for _ in range(300):
    trial([''.join(rng.choices('01',k=rng.randint(2,12))) for j in range(rng.randint(2,4))],c,False)
print('all',c)
