from circuit501 import *
from itertools import product

def brute(d,c,pos):
    if not d or not pos:return 0
    return sum(c.values())+min(sum(brute({s for s in d if s[j]==b},{s:z for s,z in c.items() if s[j]==b},pos-{j})
                              for b in b'abc') for j in pos)

rng=random.Random(501)
cases=0
for n in range(1,5):
    universe=[bytes(p) for p in product(b'abc',repeat=n)]
    for _ in range(20):
        words=rng.sample(universe,min(6,len(universe)))
        c={s:1 for s in rng.sample(universe,min(8,len(universe)))}
        clauses={s:(0,1<<i) for i,s in enumerate(words)}
        w=Work()
        t=FileDictionary(n,set(),set(words),c,w)
        m=FileCosts(t,clauses,w)
        g=graph(t,m,w)
        for x in range(1<<len(words)):
            d={s for i,s in enumerate(words) if x>>i&1}
            counts={s:rng.randrange(4) for s in c}
            pol,root=evaluate(t,g,counts,w)
            assert root(t.encode(d))[0]==brute(d,counts,set(range(n)))
            for s in universe:
                assert execute(t,t.encode(d),pol,0,s)[0]==(s in d)
            cases+=1
print('tiny',cases)
w=Work()
t=FileDictionary(3,{b'aaa'},{b'aaa'},{b'aba':1,b'aab':1},w)
g=graph(t,FileCosts(t,{},w),w)
for a in (0,1,2):
    pol,f=evaluate(t,g,{b'aba':a,b'aab':2-a},w)
    print(a,pol[t.fixed,t.sample],execute(t,t.fixed,pol,0,b'aac'))
    assert execute(t,t.fixed,pol,0,b'aac')[0]==False
