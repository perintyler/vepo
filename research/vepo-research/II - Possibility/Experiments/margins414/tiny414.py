from min414 import *
from itertools import permutations
def test(n,z):
    m={b:[[min([v for x,v in z.items() if x.bit_count()==j and bool(x&b)==f]+[BIG]) for j in range(n+1)] for f in (False,True)] for b in onebits((1<<n)-1)}
    v=min(max(z[sum(seq[:j])] for j in range(n+1)) for seq in permutations(m))
    u=threshold(m)
    assert threshold(m,False)<=u<=v
    return u,v
print("Sol",test(4,{i:int(i not in [0,1,9,6,7,15]) for i in range(16)}))
r=Random(414)
for n in range(1,8):
    for _ in range(4):
        z={i:r.randrange(10) for i in range(1<<n)}
        best=[min(v for i,v in z.items() if i.bit_count()==k) for k in range(n+1)]
        test(n,{i:v-best[i.bit_count()] for i,v in z.items()})
print("permutation bounds pass")
A=defaultdict(set,{2:{b'aa',b'ab'},3:{b'abc'}})
B=defaultdict(set,{2:{b'ab',b'ba',b'bb'},3:{b'bbb',b'cab'}})
C=defaultdict(Counter,{2:Counter({b'aa':4,b'ac':2}),3:Counter({b'abc':4,b'cba':9})})
ts,p=make(A,B,C)
v,m,out=margins(ts,p)
from itertools import product
for key in m:
    for f in (0,1):
        for k in range(7):
            costs=[]
            for d in product(*(masks(t.opt) for t,_ in ts)):
                if sum(x.bit_count() for x in d)==k and bool(d[key[0]]&key[1])==f:
                    costs.append(sum(t.replay(o^x,C[t.k]) for x,(t,o) in zip(d,ts)))
            assert min(costs+[BIG])-v[k]==m[key][f][k]
print("margins pass")
