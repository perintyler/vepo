from discover import discover
from collections import Counter
from itertools import product,combinations

def trie(X):
    T=[{}]
    finals={}
    for w in X:
        i=0
        for t in w:
            if t not in T[i]:
                T[i][t]=len(T)
                T.append({})
            i=T[i][t]
        finals[i]=1
    return [[(a,j,1) for a,j in row.items()] for row in T],{0:1},finals

def replay(prog):
    return frozenset(sum(p,()) for p in product(*prog.stages))

def oracle(k,words):
    result={}
    menus=[(x,) for x in words if x]+list(combinations(words,2))
    c=Counter()
    def search(X,room,binary,cost):
        result[X]=min(result.get(X,cost),cost)
        c['programs']+=1
        for g in menus:
            w=max(map(len,g))
            if w>room or (len(g)>1 and not binary):
                continue
            Y=frozenset(x+y for x in X for y in g)
            assert len(Y)==len(X)*len(g)
            search(Y,room-w,binary and (len(g)==1 or g[1][:len(g[0])]!=g[0]),
                   cost+sum(map(len,g)))
    search(frozenset({()}),k,True,0)
    print(c,len(result))
    return result

words=[t for n in range(4) for t in product('ab',repeat=n)]
table=oracle(3,words)
c=Counter()
for n in range(1,len(words)+1):
    for t in combinations(words,n):
        X=frozenset(t)
        got=discover(*trie(t),work=c)
        assert (got is not None)==(X in table),(X,got)
        if got:
            assert replay(got)==X
            assert got.storage()==table[X],(X,got,table[X])
            c['yes']+=1
        c['cases']+=1
        assert c['steps']<7500000 and c['scans']<7500000
print(c)
