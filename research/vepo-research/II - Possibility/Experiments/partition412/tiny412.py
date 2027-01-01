from compile412 import *
from itertools import product
def brute(D,C,free):
    if not free or not D:
        return 0
    return sum(C.values())+min(sum(brute([s for s in D if s[i]==b],{s:w for s,w in C.items() if s[i]==b},free-{i}) for b in set(s[i] for s in D)) for i in free)
r=Random(412)
L=Lim()
cases=0
for n in range(1,6):
    p=list(map(bytes,product(b'ab',repeat=n)))
    for _ in range(8):
        a=set(r.sample(p,r.randrange(min(3,len(p))+1)))
        b=set(r.sample(p,r.randrange(min(3,len(p))+1)))
        c=Counter({s:r.randint(1,4) for s in r.sample(p,r.randrange(len(p)+1))})
        t=Table(n,a,b,c,L)
        for x in masks(t.opt):
            d=t.fixed|x
            e=[s for s,j in t.index.items() if j&d]
            v,i=t.choose(d)
            assert t.replay(d,c)==brute(e,c,set(range(n)))
            for y in product(b'ab!',repeat=n):
                s=bytes(y)
                assert t.test(d,s,i)[1]==(s in e)
            cases+=1
print("passed",cases,dict(L))
keys={b'x'+bytes([i+65]) for i in range(24)}
try:
    Table(2,set(),keys,Counter(keys),Lim())
    assert False
except OverflowError as e:
    print("wide",e)

