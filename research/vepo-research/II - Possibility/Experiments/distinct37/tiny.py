from itertools import product
from distinct import reduce,fixed,count
from random import Random
rng=Random(3701)
direct=0
for n,E in [(1,[]),(2,[]),(2,[(0,1)])]:
    pre,c,post,L,m,size=reduce(n,E)
    distinct,_,_=count(n,fixed(pre,c,post,L))
    out=set()
    ways=0
    assert direct+2**len(m)<=400000
    for choices in product(*m):
        direct+=1
        image=b''.join(choices)
        if len(image)==L:
            ways+=1
            out.add(image)
    assert distinct==len(out)
    print(n,E,ways,distinct)
for n in range(1,9):
    m=[(b'',b'ab')]*n
    for i in range(n+1):
        d=[b''.join(x) for x in product(*m) if sum(map(len,x))==2*i]
        direct+=2**n
        assert set(d)=={b'ab'*i}
print('words',direct)
