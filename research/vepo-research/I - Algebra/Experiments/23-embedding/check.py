from collections import Counter,defaultdict
from itertools import combinations,product,pairwise
from embedding import Index,joint


def subsets(items):
    for n in range(len(items)+1):
        yield from combinations(items,n)


stats=Counter()
for n in range(7):
    pairs=list(combinations(range(n),2))
    for s in product(range(2),repeat=n):
        histories=defaultdict(list)
        for ids in subsets(range(n)):
            histories[tuple(s[i] for i in ids)].append(set(pairwise(ids)))
            stats['embeddings']+=1
        for t,worlds in histories.items():
            index=Index(s,t)
            stats['instances']+=1
            certain=set.intersection(*worlds)
            possible=set.union(*worlds)
            for pair in pairs:
                label='always' if pair in certain else 'sometimes' if pair in possible else 'never'
                assert index.status(*pair)==label
                stats[label]+=1
            if n<=4:
                for links in subsets(pairs):
                    ok=any(set(links)<=w for w in worlds)
                    assert ok==joint(s,t,links)
                    stats['joint']+=1
                    if not ok and set(links)<=possible:
                        stats['separate_only']+=1
print(dict(stats))
assert Index('aaa','aa').forced=={}
assert not joint('aaaa','aa',[(0,1),(2,3)])
try:
    Index('a','b')
except ValueError:
    pass
else:
    raise AssertionError
