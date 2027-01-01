from index import *
rng=Random(19001)
total=Counter()
def verify(s,m,queries,k=None,name='',cap=250000):
    w=Counter()
    idx=compile_index(s,m,min(cap,3900000-total['pairs']),w)
    if k is not None:
        assert idx is not None and w['maximum']<=k
    for i,j,length in queries:
        actual=query(s,m,idx,i,j,length,w)
        w['requested']+=length
        expected=True
        for a in range(length):
            w['scalar']+=1
            if not m[j+a]>>s[i+a]&1:
                expected=False
                break
        assert expected==actual
        w['answers']+=1
        w['hits']+=actual
    if name:print(name,len(s),dict(w))
    w['cases']=1
    total.update(w)
    assert total['scalar']+total['fallback']<=5_000_000 and total['cases']<=4000
    return w
# Arbitrary self-accepting binary masks.
for n in range(1,6):
    queries=[(i,j,l) for i in range(n) for j in range(n) for l in range(1,n-max(i,j)+1)]
    for items in product([(0,1),(0,3),(1,2),(1,3)],repeat=n):
        s,m=map(list,zip(*items))
        verify(s,m,queries)
print('small',dict(total))
# Random deterministic states, classes stable on each emitted mask.
for trial in range(100):
    k=rng.randrange(1,9)
    table=[]
    for q in range(k):
        partition_ids=[rng.randrange(4) for _ in range(8)]
        succ=[rng.randrange(k) for _ in range(4)]
        table.append([(sum(1<<i for i,d in enumerate(partition_ids) if c==d),succ[c]) for c in partition_ids])
    s=[rng.randrange(8) for i in range(128)]
    state=rng.randrange(k)
    m=[]
    for x in s:
        mask,state=table[state][x]
        m.append(mask)
    queries=[]
    for t in range(40):
        l=rng.randrange(1,129)
        queries.append((rng.randrange(129-l),rng.randrange(129-l),l))
    verify(s,m,queries,k)
print('machines',dict(total))
for n in [256,1024,4096]:
    queries=[(0,i,n-i) for i in range(1,65)]
    # Stable but nonuniform two-state masks. Even shifts keep the trace.
    s=[2*(i%2)+rng.randrange(2) for i in range(n)]
    m=[3<<(2*(i%2)) for i in range(n)]
    verify(s,m,queries,2,'periodic')
    # Unstructured sparse exceptions and a deliberate fallback.
    s=[0]*n
    m=[rng.choice([1,3]) for _ in range(n)]
    verify(s,m,queries,name='nested',cap=50000)
    verify(s,m,queries,name='forced',cap=1)
    # Half tuples have many matches, parents much fewer distinct options.
    s=[0]*n
    m=[]
    for i in range(n//16):
        z=[3 if (i>>t)&1 else 1 for t in range(8)]
        m.extend(z+z)
    verify(s,m,queries,name='diagonal',cap=100000)
print('total',dict(total))

