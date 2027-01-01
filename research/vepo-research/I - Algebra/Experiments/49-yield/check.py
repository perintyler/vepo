from itertools import product
from math import prod
from random import Random
from estimate import *

def oracle(menus,c):
    data=Counter()
    for v in product(*menus):
        data[b''.join(w for w,p in v)]+=prod(p for w,p in v)
        c['vectors']+=1
    return data

def expectation(data,m):
    W=sum(data.values())
    return Fraction(sum(W**m-(W-p)**m for p in data.values()),W**m)

def trial(menus,c):
    data=oracle(menus,c)
    for length in set(map(len,data)):
        f=Family(menus,length)
        d={x:w for x,w in data.items() if len(x)==length}
        assert f.total==sum(d.values())
        for m,k in [(1,2),(2,1),(8,10),(129,256)]:
            D=expectation(d,m)
            a,b=estimate(f,m,k,c)
            assert a<=D<=b and k*b<=(k+1)*a
            c['cases']+=1
            if len(d)>1:
                c['nontrivial']+=1
r=Random(4907)
alphabet=[b'',b'0',b'1',b'00',b'01']
C=Counter()
for a,b,c,d in product(alphabet,repeat=4):
    trial([[(a,1),(b,2)],[(c,1),(d,1)]],C)
for _ in range(500):
    trial([[(r.choice(alphabet),r.randrange(1,5)) for _ in range(r.randrange(1,4))]
           for j in range(r.randrange(7))],C)
print('small',C)
for n,m in [(20,100),(160,2),(90,1000)]:
    f=Family([[(b'a',1),(b'b',1)]]*n,n)
    c=Counter()
    a,b=estimate(f,m,10,c)
    D=Fraction((1<<n)**m-((1<<n)-1)**m,(1<<n)**(m-1))
    assert a<=D<=b
    print('uniform',n,m,float(a),float(D),float(b),c)
    C.update(c)
f=Family([[(b'x',2**500),(b'y',1),(b'y',1)]],1)
for m in [2,2**100,2**500,2**2000]:
    c=Counter()
    a,b=estimate(f,m,1000,c)
    assert 1<=a<=b<=2
    print('large',m.bit_length(),float(a),float(b),c)
    C.update(c)
assert C['vectors']<=100000
print('total',C)
