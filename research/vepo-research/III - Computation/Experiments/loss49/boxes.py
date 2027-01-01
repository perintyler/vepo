from itertools import permutations, combinations, product
left=100000
def pay(n=1):
    global left
    if n>left:raise RuntimeError('cap')
    left-=n

def partitions(s):
    pay()
    if not s:
        yield []
        return
    first=min(s)
    for box in by_point[first]:
        pay()
        if box<=s:
            for tail in partitions(s-box):
                yield [box]+tail

for n in (1,2,3):
    U=set(range(1,1<<n))
    by_point={v:[] for v in U}
    for pattern in product(range(3),repeat=n):
        pay()
        if 1 not in pattern:continue
        box={v for v in U if all(x==2 or (v>>i)&1==x for i,x in enumerate(pattern))}
        for p in box:by_point[p].append(box)
    count=worst=ties=extra=0
    for boxes in partitions(U):
        pay()
        count+=1
        graph=set()
        single=[next(b for b in boxes if 1<<i in b) for i in range(n)]
        assert len({id(b) for b in single})==n
        missing=0
        for i,j in combinations(range(n),2):
            pay()
            both=(1<<i)|(1<<j)
            assert not (both in single[i] and both in single[j])
            if both not in single[i] and both not in single[j]:missing+=1
            graph.add((j,i) if both in single[j] else (i,j))
        assert len(boxes)>=n+missing
        for p in permutations(range(n)):
            pay(len(U)+len(graph))
            actual=sum(len({next(i for i in p if v>>i&1) for v in box}) for box in boxes)
            lower=n+sum(p.index(i)>p.index(j) for i,j in graph)
            assert actual>=lower
            ties+=actual==lower
            extra+=actual>lower
            worst=max(worst,actual-lower)
    print('cube',n,'partitions',count,'tight',ties,'strict',extra,'largest slack',worst)
for n in range(2,5):
    pairs=list(combinations(range(n),2))
    sums=[]
    for q in product((0,1),repeat=len(pairs)):
        graph=[(i,j) if z else (j,i) for (i,j),z in zip(pairs,q)]
        total=0
        for p in permutations(range(n)):
            pay(1+len(graph))
            total+=2**sum(p.index(i)<p.index(j) for i,j in graph)
        sums.append(total)
    assert sums[0]==max(sums)
    print('tournaments',n,len(sums),'scaled z-half range',min(sums),max(sums))
print('charges',100000-left)
