from band import *
rng=Random(1808)
n=4096
shifts=64
log=Counter()
for kind in ('sparse','alternating','mostly_bad','one_failure'):
    s=[rng.randrange(100)==0 for i in range(n)]
    if kind=='alternating':s=[i%2 and rng.randrange(2) for i in range(n)]
    ds=list(range(1,1+shifts))
    if kind=='alternating':ds=[2*d for d in ds]
    m=[3 if s[j] or any(j>=d and s[j-d] for d in ds) else 1 for j in range(n)]
    if kind=='mostly_bad':
        m=[3 if s[j] else 1 for j in range(n)]
    if kind=='one_failure':
        j=next(j for j in range(n//2,n) if not s[j] and s[j-1])
        m[j]=1
    assert set(m)=={1,3}
    edits=[[(0,0,[0]*d),(n-d,n,[])] for d in ds]
    answer,c=plan(s,m,edits)
    log.update(c)
    bits=sum(int(x)<<i for i,x in enumerate(s))
    F=sum(int(x==1)<<i for i,x in enumerate(m))
    active=[j for j,x in enumerate(s) if x]
    nominal=actual=words=sparse=0
    for d,expected in zip(ds,answer):
        # count aligned 64-bit destination words with one shifted source
        # word (including high carry), preprocessing excluded.
        assert expected==(not ((bits<<d)&F))
        nominal+=n-d
        for j in range(0,n,64):
            words+=1
            if ((bits<<d)&F)&(((1<<64)-1)<<j):break
        for i in range(n-d):
            actual+=1
            if s[i] and m[i+d]==1:break
        for i in active:
            if i>=n-d:break
            sparse+=1
            if m[i+d]==1:break
    print(kind,'accept',sum(answer),'ones',sum(s),'forced',m.count(1),'full',nominal,'direct',actual,'word_tests',words,'sparse_tests',sparse,'operand_bytes',c['operand_bytes'],'multiplies',c['calls'],'scalar',c['scalar'])
print(dict(log))
assert log['logical']<2000000
