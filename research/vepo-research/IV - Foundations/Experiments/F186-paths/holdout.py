from alternatives import Probe,Source,advise,verify,limits,_cost,_CHOICES
from itertools import product
X=list(product((False,True),repeat=4))
F=[x for x in X if sum(x[:2])==sum(x[2:])==1]
H=[x for x in X if sum(x)==3]
T=[X[-1]]
assert 2*31880+20*64+(16+12)*15*4<500000
for r,values,weights in [(1,F,[1]),(2,F*2+T*4,[1,1,2,2]),(3,F*2+H,[1]*4+[2]*4),(4,F,[1,1])]:
    scores=[sum(_cost(c,[x])*w for c,w in zip(_CHOICES[r],weights)) for x in X]
    assert max(scores)==limits(sum(weights),r)[0]
    words=tuple(values)
    costs=[_cost(c,words) for c in _CHOICES[r]]
    assert set(costs)=={limits(len(words),r)[0]}
    panel=tuple(tuple(Probe(Source('1'*64,'same.py'),not a) for a in x) for x in words)
    result=verify(panel,r,advise(words,r),lambda d,n:dict.fromkeys(n,False))
    assert result.sources==1 and sum(map(len,result.batches))==costs[0]
    print(r,max(scores),costs,result.sources)
