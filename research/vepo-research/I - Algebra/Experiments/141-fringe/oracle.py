from shape import minimum,_trie
from fringe import bounded
from test_shape import A,check
from itertools import product
from collections import Counter
from random import Random
rng=Random(141)
total=Counter()
def compare(i,e,t):
    full=_trie(t)
    target=minimum(i,e,t)
    for mode in (0,1):
        stats=Counter()
        def children(p):
            x=full.get(p,[])[:]
            if mode:rng.shuffle(x)
            return x
        proxy=bounded(i,e,children,stats)
        assert check(proxy,i,e,t)
        assert target.size(i)==proxy.size(i),(t,i,e,target,proxy)
        assert stats['visits']<=4*(stats['guard']-1)
        total.update(stats)
        total['plans']+=1
        total['all']+=len(_trie(t.keys()|e))
        total['opt']+=proxy.size(i)
for labels in product(range(3),repeat=4):
    core=[b'a/b/c',b'a/b/d',b'a/e',b'f']
    i={p:A for p,v in zip(core,labels) if v==1}
    e={p for p,v in zip(core,labels) if v==2}
    for mult in product([0,1,2,6],repeat=3):
        t=i.copy()
        for prefix,m in zip([b'',b'a/',b'a/b/'],mult):
            for k in range(m):
                s=prefix+str(k).encode()
                if m==1 or k%2:t.update({s+b'/u':A,s+b'/v':A})
                else:t[s]=A
        compare(i,e,t)
print(total)
total.clear()
compare({}, {b'g/x/y'}, {str(i).encode():A for i in range(2000)})
compare({}, {b'g/x/y'}, {b'g/'+b'a/'*400+b'x':A})
print(total)
