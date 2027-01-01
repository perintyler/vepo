from itertools import product, permutations, combinations
from collections import Counter
from trails import count, trails, schedule

stats = Counter()
def verify(n, edits):
    jobs = list(range(n))
    lookup = []
    for j in jobs:
        lookup.append([(c, *e[j]) for c, e in enumerate(edits) if j in e])
    seen = set()
    outputs = set()
    for order in permutations(jobs):
        stats['permutations'] += 1
        tree = [0]*len(edits)
        for j in order:
            if any(tree[c]!=a for c,a,b in lookup[j]):
                break
            for c,a,b in lookup[j]:
                tree[c] = b
        else:
            stats['successes'] += 1
            outputs.add(tuple(tree))
            seen.add(tuple(tuple(j for j in order if j in e) for e in edits))
    assert len(outputs)<=1
    local = {c:list(trails(e,0)) for c,e in enumerate(edits)}
    got, cost = count(local)
    assert got==len(seen), (edits, got, len(seen))
    stats['instances'] += 1
    stats['classes'] += got
    stats['compressed'] += cost
    stats['tuples'] += __import__('math').prod(map(len,local.values()))
    return seen

def betweenness(n):
    triples=[(a,b,c) for a,b,c in permutations(range(n),3) if a<c]
    for pair in product(triples, repeat=2):
        edits=[{a:(0,1),b:(1,0),c:(0,1)} for a,b,c in pair]
        seen=verify(n, edits)
        actual={tuple(tuple(j for j in order if j in t) for t in pair)
                for order in permutations(range(n))
                if all(min(order.index(a),order.index(c))<order.index(b)<
                       max(order.index(a),order.index(c)) for a,b,c in pair)}
        assert actual==seen

if __name__=='__main__':
    for n in (3,4,5):
        betweenness(n)
    trans=list(product(range(2),repeat=2))
    for v in product(trans, repeat=6):
        verify(3,[{j:v[2*j], (j+1)%3:v[2*j+1]} for j in range(3)])
    # Overlapping triangles, pendant paths, branch resources, loops, cycles.
    for sets in [((0,1,2),(1,2,3),(2,3,4)),((0,1),(1,2),(2,0),(2,3),(3,4),(4,2)),
                 ((0,1,2),(1,3),(3,4),(0,4)),((0,1,2),(1,3),(1,4))]:
        for mask in range(1<<len(sets)):
            verify(5,[{j:(0,0) if mask>>i&1 else (k%2,1-k%2) for k,j in enumerate(s)}
                      for i,s in enumerate(sets)])
    print(dict(stats))
    for n in (3,10,64,256):
        local={i:[(i,(i+1)%n),((i+1)%n,i)] for i in range(n)}
        total, work=count(local)
        assert total==2**n-2 and work==2
        print('cycle',n,total,work)
