"""Independent finite optimization of identification and acquisition."""
from functools import cache
from itertools import combinations


def check(n):
    allbits = (1<<n)-1
    masks = range(1,allbits+1)

    @cache
    def split(worlds):
        return {(yes,worlds-yes,q) for q in range(1,allbits+1)
                if (yes := frozenset(f for f in worlds if not f&q)) and yes!=worlds}

    @cache
    def cost(worlds):
        if len(worlds)<=1:
            return 0
        return 1+min(max(cost(y),cost(z)) for y,z,_ in split(worlds))

    @cache
    def solve(worlds,seen,alias):
        def keys(t):
            return t if not alias else (1 if t else 0)

        def paid(f):
            return not (keys(allbits^f) & ~keys(seen))

        if len(worlds)==1:
            return int(not paid(next(iter(worlds))))
        # Include non-splitting successes when they reveal new paths.
        value = 1+min(max(solve(y,seen|q,alias),solve(z,seen,alias))
                      for y,z,q in split(worlds))
        safe = allbits
        for f in worlds:
            safe &= ~f
        if safe & ~seen:
            value = min(value,1+solve(worlds,seen|safe,alias))
        possible = any(len(y)==len(z)==1 and paid(next(iter(z))) for y,z,_ in split(worlds))
        assert (value==1)==possible
        return value

    total = antichains = nested_saves = alias_saves = 0
    for k in range(2,(5 if n==4 else len(masks)+1)):
        for sample in combinations(masks,k):
            worlds = frozenset(sample)
            t = cost(worlds)
            direct = solve(worlds|{0},0,False)
            copied = solve(worlds|{0},0,True)
            total += 1
            assert t <= copied <= direct <= t+1
            if all((a&b) not in (a,b) for a,b in combinations(sample,2)):
                antichains += 1
                assert direct==t+1
                alias_saves += copied==t
            else:
                nested_saves += direct==t
    if n==2:
        assert cost(frozenset((1,2,3)))==solve(frozenset(range(4)),0,False)==2
        assert solve(frozenset((0,1)),0,False)==2
        assert solve(frozenset((1,3)),0,False)==1
    print(n,total,antichains,nested_saves,alias_saves,"cached states",solve.cache_info().currsize)


for n in (2,3,4):
    check(n)

# Six singleton failures and the three complementary key pairs.
codes = tuple(range(1,7))
keys = {i:min(i,7-i) for i in codes}
for loss in (0,*codes):
    live = set(codes)-{loss}
    wanted = {keys[i] for i in live}
    hits = set()
    missing = 0
    for q in (1,2,4):
        if loss&q:
            missing |= q
        else:
            hits.update(keys[i] for i in codes if i&q)
    assert missing==loss and hits==wanted
print("7 mixed-word outcomes covered")

