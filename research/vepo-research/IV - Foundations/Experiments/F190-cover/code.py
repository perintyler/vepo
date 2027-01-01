from functools import cache
from random import Random
rng=Random(190)
@cache
def design(k,r):
    return [i for i in range(1,1<<k) for _ in range(r-(i==1))]
@cache
def layout(k,r,skip):
    C=design(k,r)
    piv=[C.index((1<<i) if skip!=1<<i else skip^(1<<((i+1)%k))) for i in range(k)]
    free=[i for i,x in enumerate(C) if x!=skip and i not in piv]
    return tuple(piv),tuple(free)
def syndrome(k,r,s):
    v=0
    for i,x in enumerate(design(k,r)):
        if s>>i&1:v^=x
    return v
def send(k,r,s,flag):
    C=design(k,r)
    z=syndrome(k,r,s)
    j=next((i for i,x in enumerate(C) if x==z and s>>i&1),None)
    skip=z if j is None else 0
    h=s if j is None else s^(1<<j)
    piv,free=layout(k,r,skip)
    word=sum((h>>i&1)<<q for q,i in enumerate(free))
    if not skip:return 2*word+((flag>>j&1) if j is not None else 0),j
    cut=2<<(len(C)-k)
    return cut+(0 if skip==1 else skip<<(len(C)-k-r))+word,j
def size(k,r):
    n=len(design(k,r))
    return (2<<(n-k))+(1<<(k+n-r-k))
def recv(k,r,word):
    assert 0<=word<size(k,r)
    n=len(design(k,r))
    cut=2<<(n-k)
    if word>=cut:
        skip,data=divmod(word-cut,1<<(n-r-k))
        if skip<2:skip,data=1,word-cut
        flag=0
    else:
        skip=0
        data,flag=divmod(word,2)
    piv,free=layout(k,r,skip)
    x=sum((data>>q&1)<<j for q,j in enumerate(free))
    v=skip^syndrome(k,r,x)
    if skip and skip&(skip-1)==0 and v&skip:
        v^=1<<(skip.bit_length()%k)
    return x|sum((v>>q&1)<<j for q,j in enumerate(piv)),flag
def check(k,r,s,c):
    global count
    n=len(design(k,r))
    assert count+n<=1800000
    count+=n
    w,j=send(k,r,s,c)
    h,b=recv(k,r,w)
    assert (s==h and j is None) or (s^h==1<<j and s>>j&1 and b==c>>j&1)
count=0
for k,r in ((2,3),(3,2),(4,3),(5,4),(7,6)):
    n=len(design(k,r))
    print(k,r,n,(size(k,r)-1).bit_length(),size(k,r)/(1<<n))
    for s in range(1<<n) if n<=14 else [rng.getrandbits(n) for _ in range(500)]:
        for c in (0,(1<<n)-1):check(k,r,s,c)
    if k>=4:assert size(k,r)<=1<<(n-2)
print('units',count)
