from binary_normal import normalize_binary
from itertools import product
from collections import Counter

def raw(s):
    return bytes(sorted(int('1'+x,2) for x in s))

def oracle(X):
    r=['']
    for g in X:
        r=[s+''.join(w) for s in r for w in g]
        totals['extra']+=len(r)
    return raw(r)

def key(X):
    return tuple(tuple(sorted(int('1'+''.join(w),2) for w in g)) for g in X)

menus=[[] for _ in range(8)]
for d in range(1,8):
    for bits in product('01',repeat=d):
        s=''.join(bits)
        menus[d].append((s,))
        for i in range(d+1):
            if s[:i]<s[i:]:
                menus[d].append((s[:i],s[i:]))

classes={}
totals=Counter()
def visit(stages,words,budget):
    totals['plans']+=1
    observed=raw(words)
    norm=normalize_binary(stages,work=totals)
    assert normalize_binary(norm)==norm
    k=key(norm)
    if observed in classes:
        assert classes[observed]==k,(words,classes[observed],k,stages)
    else:
        assert oracle(norm)==observed
        classes[observed]=k
    totals['ambiguous']+=len(set(words))<len(words)
    assert totals['plans']<=1000000 and totals['products']+totals['extra']<5000000
    for d in range(1,budget+1):
        for g in menus[d]:
            new=tuple(x+y for x in words for y in g)
            totals['products']+=len(new)
            visit(stages+(g,),new,budget-d)

visit((),('',),7)
print(len(classes),totals)
