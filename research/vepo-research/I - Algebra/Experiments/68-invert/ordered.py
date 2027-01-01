from factor_graph import factor_binary
from binary_normal import normalize_binary
from collections import Counter
from random import Random
from itertools import product,combinations

def trie(X):
    rows=[{}]
    finals={}
    for w,v in X.items():
        i=0
        for t in w:
            if t not in rows[i]:
                rows[i][t]=len(rows)
                rows.append({})
            i=rows[i][t]
        finals[i]=v
    return [[(x,j,1) for x,j in row.items()] for row in rows],{0:1},finals

def literal(plan):
    return Counter(sum(p,()) for p in product(*plan))

def catalog(words):
    menus=[(x,) for x in words if x] + list(combinations(words,2))
    result={}
    def search(stages,room):
        v=literal(stages)
        mass=sum(v.values())
        while mass<=8:
            form=normalize_binary(stages)
            assert result.setdefault(frozenset(v.items()),form)==form
            v.update(v.copy())
            stages=[((),())]+stages
            mass*=2
        clean=[g for g in stages if g!=((),())]
        for g in menus:
            d=max(map(len,g))
            if d<=room:
                search(clean+[g],room-d)
    search([],3)
    return result

def trial(X,truth,c):
    result=factor_binary(*trie(X),work=c)
    assert result==truth,(X,result,truth)
    if result is not None:
        assert literal(result)==X
        c['yes']+=1
    c['cases']+=1
    assert c['cases']<=50000

words=[w for n in range(4) for w in product('ab',repeat=n)]
table=catalog(words)
c=Counter()
for n in range(1,16):
    for W in combinations(words,n):
        X=Counter(W)
        trial(X,table.get(frozenset(X.items())),c)
print('sets',c,flush=True)
for s,f in table.items():
    trial(Counter(dict(sorted(s))),f,c)
rng=Random(680)
for _ in range(1500):
    X=Counter(rng.choices(words,k=rng.choice([2,4,8])))
    trial(X,table.get(frozenset(X.items())),c)
print('catalog',len(table),c,flush=True)
for _ in range(1000):
    stages=[tuple(rng.choices(words,k=rng.randint(1,2))) for _ in range(rng.randint(1,8))]
    trial(literal(stages),normalize_binary(stages),c)
print('all',c)
