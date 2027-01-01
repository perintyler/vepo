from itertools import product
from collections import Counter
def outputs(w):
    for x in product(range(2),repeat=3):
        yield ''.join('aba'[i] for i in w if x[i])
seen=Counter()
words=[tuple(outputs(p)) for n in range(5) for p in product(range(3),repeat=n)]
for A in words:
    for B in words:
        small=all(A[i]==B[i] for i in (1,2,3,4,6))
        assert small==(A==B)
        seen[small]+=1
print(seen)

# X0 gates ab vs ba. Positive X1 and X2 erase differences by padding.
def transform(p,i):
    out=[]
    for x,g in p:
        if x=='a':
            out.extend([('a',g),('b',g)])
        else:
            out.extend([('a',i),('b',g),('a',g),('b',i)])
    return out
p,q=[transform(transform([(x,0) for x in s],1),2) for s in ('ab','ba')]
def emit(p,x):
    return ''.join(t for t,i in p if x[i])
for x in product(range(2),repeat=3):
    assert (emit(p,x)!=emit(q,x))==(x==(1,0,0))
# Need failure on 111 for pairwise projection; the above misses this.
