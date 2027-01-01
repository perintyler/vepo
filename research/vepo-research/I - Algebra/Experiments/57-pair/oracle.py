from itertools import product
from collections import Counter
from random import Random
from free import common,times,finish,down
from trace_pair import compile_pair,_earliest
from trace_plan import compile_traces

def trial(a,b,c,exact):
    p=compile_pair(a,b,work=c)
    z=compile_traces([a,b],work=c)
    assert p.stages==z.stages,(a,b,p,z)
    c.update(cases=1,tokens=len(a)+len(b),stages=len(p.stages))
    if not exact:
        return
    D=common([a,b])
    earliest=[len(b)+1]*(len(a)+1)
    for w in D:
        i=finish(w,a)
        earliest[i]=min(earliest[i],finish(w,b))
    assert _earliest(a,b,Counter())==earliest
    ranks={}
    for i,(lo,hi) in enumerate(p.intervals):
        for j in range(len(b)+1):
            c['cuts']+=1
            P=common([a[:i],b[:j]])
            Q=common([a[i:],b[j:]])
            legal=times(P,Q)==D
            assert legal==(lo<=j<=hi),(a,b,p,i,j)
            if legal:
                c['legal']+=1
                rank=max(map(len,P))
                ranks.setdefault(rank,(i,j))
    assert p.cuts==tuple(ranks.values()),(a,b,ranks,p)
    assert c['cuts']<=150000
s=[''.join(t) for n in range(6) for t in product('ab',repeat=n)]
c=Counter()
for a,b in product(s,repeat=2):
    trial(a,b,c,True)
print('binary',c)
rng=Random(570)
c=Counter()
for k in range(5000):
    alpha='abcdefghij'[:rng.randint(1,10)]
    a,b=[''.join(rng.choices(alpha,k=rng.randint(0,20))) for _ in range(2)]
    trial(a,b,c,False)
print('random',c)
