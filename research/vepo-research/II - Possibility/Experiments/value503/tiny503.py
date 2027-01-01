from front503 import *
from itertools import product as tuples
def tree(d,c,unused):
    if not d or not unused or not c:return 0
    return sum(c.values())+min(sum(tree({s for s in d if s[i]==b},{s:z for s,z in c.items() if s[i]==b},unused-{i})
                                   for b in b'abc') for i in unused)
Q=[b'abb',b'bab',b'bba']
assert [tree({b'aaa'},dict.fromkeys(s,1),{0,1,2}) for s in ((Q[0],Q[1]),(Q[0],Q[2]),(Q[1],Q[2]),Q)]==[2,2,2,4]
w=Work()
assert stats(prune([(7,-1),(6,1),(7,0)],w),w)[:2]==(Fraction(13,2),Fraction(1,2))
rng=random.Random(503)
for _ in range(300):
    W=list(map(bytes,tuples(b'abc',repeat=3)))
    keys=set(rng.sample(W,rng.randrange(8)))
    v={k:{0:6,1:rng.randrange(-2,3),2:rng.randrange(-2,3),4:rng.randrange(-2,3)} for k in rng.sample(W,7)}
    t=FileDictionary(3,keys,keys,dict.fromkeys(v,1),w)
    g=graph(t,FileCosts(t,{},w),w)
    F=front(t,g,t.fixed,v,0,7,w)
    tot=Counter()
    costs=[]
    for x in range(8):
        c=profile(t,v,x)
        tot.update(c)
        z=tree(keys,c,{0,1,2})
        assert z==min(f[0]+sum(f[i+1] for i in range(3) if x>>i&1) for f in F)
        costs.append(z)
    a,b,_=stats(F,w)
    assert a*8==tree(keys,tot,{0,1,2})
    assert (a-b)*8==sum(costs)
print('300 families, 2400 masks, pair triple and fair bit checks')
