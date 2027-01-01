from collections import Counter
from itertools import product
from free import common,times,finish
from trace_cuts import _rules,_boundaries,compile_sparse
from trace_plan import compile_traces

c=Counter()
def trial(words):
    c['menus']+=1
    D=common(words)
    rows,w,rules=_rules(words,c,10000,500000)
    cuts,heights=_boundaries(rows,w,rules,c)
    expect={}
    for k in product(*(range(len(x)+1) for x in words)):
        c['cuts']+=1
        P=common([x[:a] for x,a in zip(words,k)])
        Q=common([x[a:] for x,a in zip(words,k)])
        legal=times(P,Q)==D
        candidate=all(all(a>=b for a,b in zip(k,v)) for row,j in zip(rules,k)
                      for cell in row[1:j+1] for v in cell)
        assert legal==candidate,(words,k,P,Q,D)
        if legal:
            c['legal']+=1
            r=max(map(len,Q))
            earliest=tuple(max(finish(t,x) for t in P) for x in words)
            assert expect.setdefault(r,earliest)==earliest
    assert sorted(expect,reverse=True)==list(heights)
    assert tuple(expect[h] for h in heights)==cuts
    assert compile_sparse(words)==compile_traces(words)
    assert c['cuts']<=500000 and c['matches']<=500000 and c['triggers']<=1500000

for n,m in ((4,2),(3,3)):
    s=[''.join(t) for j in range(n+1) for t in product('ab',repeat=j)]
    for words in product(s,repeat=m):
        trial(words)
    print(c)
