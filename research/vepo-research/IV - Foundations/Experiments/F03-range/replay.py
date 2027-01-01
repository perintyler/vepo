"""F03 deterministic verification over integer-scaled alphabets."""
from itertools import combinations, product
from collections import Counter


def degree(values):
    a = list(values)
    for i in range(len(a).bit_length()-1):
        for j in range(len(a)):
            if j & (1 << i):
                a[j] -= a[j ^ (1 << i)]
    return max([i.bit_count() for i,x in enumerate(a) if x]+[0])


def inspect(alphabet):
    pairs = [3,5,6,9,10,12]
    valid, vanishing = Counter(), Counter()
    for base in alphabet:
        diffs = [y-base for y in alphabet]
        for weights in product(diffs,repeat=6):
            support = sum(bool(w) for w in weights)
            vals = [base+sum(w for p,w in zip(pairs,weights) if p & x == p) for x in range(16)]
            if not set(vals) <= set(alphabet):
                continue
            valid[support] += 1
            assert degree(vals) <= 2
            if support and vals[15] == base:
                vanishing[support] += 1
    squares = [v for v in product(alphabet,repeat=4)
               if v[0]==v[3] and v[1]!=v[0] and degree(v)<=1]
    print(alphabet,'square',len(squares),'graphs',sorted(valid.items()),'hidden',sorted(vanishing.items()))
    assert bool(squares) == (alphabet[1]*2 == alphabet[2])
    assert bool(vanishing) == (alphabet in [(0,1,2),(0,1,3),(0,2,3)])
    if not vanishing:
        assert max(valid) == 1


def obstruction():
    # n=6, radius 3. Every pair of distinct legal size-three probes.
    # A hidden triangle iff no probe intersects its vertices exactly twice.
    triples = [x for x in range(64) if x.bit_count()==3]
    count = calls = invisible = 0
    for rows in combinations(triples,2):
        cols = [{j for j,u in enumerate(rows) if u>>i & 1} for i in range(6)]
        for t in triples:
            i,j,k = [u for u in range(6) if t>>u & 1]
            a,b,c = cols[i],cols[j],cols[k]
            equal = (a&b)==(b&c)==(c&a)
            def f(x):
                p,s,w = (x>>u & 1 for u in [i,j,k])
                return 1+2*p*s-s*w-p*w
            hidden = all(v==1 for v in [f(x) for x in rows])
            assert hidden == equal
            assert f(63^(1<<k)) == 3
            invisible += hidden
            calls += 3
            count += 1
    print('incidence checks',count,'invisible',invisible,'evaluations',calls)
    for name,values in [('triangle',[1,1,1,3,1,0,0,1]),
                        ('switch',[1,1,1,2,1,0,1,1])]:
        # Switch has +1 on pair 01 and -1 on pair 02.
        print(name,'scalar',degree(values),'indicators',
              [degree([int(x==label) for x in values]) for label in sorted(set(values))])
        assert degree(values)==2
        assert max(degree([int(x==label) for x in values]) for label in set(values))==3


for a in [(0,1,2),(0,1,3),(0,1,4),(0,2,3),(0,2,5),(0,3,4)]:
    inspect(a)
obstruction()
