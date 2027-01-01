from itertools import product,combinations
units=0
for n in range(3,7):
    E=list(combinations(range(n),2))
    dist=[0]*(n+1)
    for word in product((0,1),repeat=len(E)):
        units+=n
        assert units<230000
        inp=[set() for _ in range(n)]
        for (i,j),b in zip(E,word):
            inp[i].add(b)
            inp[j].add(1-b)
        dist[sum(len(s)==1 for s in inp)]+=1
    assert dist[2] and not sum(dist[3:])
    print(n,'active counts',dist)
print('vertex checks',units)
