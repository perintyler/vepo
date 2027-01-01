from itertools import product,combinations
from random import Random
rng=Random(166)
def outputs(f):
    return [(f>>i)&1 for i in range(4)]
joint=[[len(set(zip(outputs(f),outputs(g)))) for g in range(16)] for f in range(16)]
units=0
def score(v,w):
    global units
    units+=1
    assert units<530000
    return sum(c*joint[v[i]][v[j]] for (i,j),c in w.items())
def edges(n):
    return list(combinations(range(n),2))
def check(n,w,alphabet):
    val=max(score(v,w) for v in product(range(alphabet),repeat=n))
    cut=max(sum(c for (i,j),c in w.items() if v[i]!=v[j]) for v in product(range(3),repeat=n))
    global units
    units+=3**n
    assert val==2*sum(w.values())+2*cut
    return val
print('four',check(4,dict.fromkeys(edges(4),1),16))
for n in range(2,6):
    a,r=divmod(n,3)
    assert check(n,dict.fromkeys(edges(n),1),8)==4*len(edges(n))-3*a*(a-1)-2*r*a
    for _ in range(9):
        check(n,{e:rng.randrange(8) for e in edges(n)},8)
print('weighted',36,'units',units)
for k in (1,2,4,8,16):
    print('blocks',k,'separate',24**k+18*k,'joint',22**k+18*k)
