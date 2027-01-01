from trace_product import factor_counts,histogram
from itertools import product,combinations_with_replacement
from collections import Counter

def times(p,q):
    s=Counter()
    for a,v in p.items():
        for b,w in q.items():
            s[a+b]+=v*w
    return s

def freeze(s):
    return tuple(sorted(s.items()))

def key(s,h):
    return freeze(s),freeze(h)

words=[w for n in range(3) for w in product('ab',repeat=n)]
menus=[Counter(m) for k in range(1,4) for m in combinations_with_replacement(words,k)]
truth={}
inputs=set()
profiles=set()
work=Counter()
c=Counter()
for p,q in product(menus,repeat=2):
    s=times(p,q)
    h=histogram(q)
    profiles.add(freeze(h))
    inputs.add(freeze(s))
    assert key(s,h) not in truth
    truth[key(s,h)]=(p,q)
    c['products']+=1
    c['classes']+=len(s)
print('catalog',len(menus),len(inputs),len(profiles),c,flush=True)
for s0 in sorted(inputs):
    s=dict(s0)
    for h0 in sorted(profiles):
        h=dict(h0)
        if max(map(len,s))-max(h)>2 or sum(s.values())>3*sum(h.values()):
            continue
        expected=truth.get((s0,h0))
        got=factor_counts(s,h,work=work)
        assert got==expected,(s,h,expected,got)
        c['queries']+=1
        c['accepted']+=bool(got)
        assert c['queries']<500000 and work['splits']<2000000
print(c,work)
