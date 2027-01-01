from itertools import product
from collections import Counter
from random import Random
from free import common,times
from trace_triple import compile_triple
from trace_cuts import compile_sparse
from trace_plan import compile_traces

def trial(words,c,exact):
    p=compile_triple(*words,work=c)
    z=compile_traces(words,work=c)
    s=compile_sparse(words,work=c)
    assert p.stages==z.stages==s.stages,(words,p,z,s)
    c.update(cases=1,tokens=sum(map(len,words)),stages=len(p.stages))
    assert c['cells']<=2500000 and c['raw_edges']<=500000
    if not exact:
        return
    D=common(words)
    ranks={}
    for cut in product(*(range(len(w)+1) for w in words)):
        c['cuts']+=1
        P=common([x[:i] for x,i in zip(words,cut)])
        Q=common([x[i:] for x,i in zip(words,cut)])
        legal=times(P,Q)==D
        assert legal==p.legal(cut),(words,p,cut)
        if legal:
            c['legal']+=1
            rank=max(map(len,P))
            ranks.setdefault(rank,cut)
    assert p.cuts==tuple(ranks.values()),(words,ranks,p)
    assert c['cuts']<=500000
s=[''.join(t) for n in range(4) for t in product('ab',repeat=n)]
c=Counter()
for words in product(s,repeat=3):
    trial(words,c,True)
print('binary',c,flush=True)
rng=Random(590)
for k in range(3000):
    alpha='abcdefghij'[:rng.randint(1,10)]
    words=[''.join(rng.choices(alpha,k=rng.randint(0,16))) for _ in range(3)]
    trial(words,c,False)
print('random+cumulative',c,flush=True)
